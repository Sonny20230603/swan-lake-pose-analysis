from pathlib import Path
from collections import deque
from scipy.optimize import linear_sum_assignment
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

HERE = Path(__file__).resolve().parent
MODEL = HERE.parent.parent / "models/pose_landmarker_heavy.task"
LABELS = ["Extension derrière", "Courus", "Échappés", "Cabriole devant", "Grand jeté", "Pirouette", "Sissonne fermée", "Extension seconde", "Tour en l’air", "Cabriole derrière", "Waltz step / Balancé"]
HZ = 12

def clothing(frame, selected):
    h, w = frame.shape[:2]
    joints = [selected[i] for i in (11, 12, 23, 24)]
    if min(j.visibility for j in joints) < .55:
        return None
    corners = np.array([[j.x*w, j.y*h] for j in joints])
    pixels = []
    for y in np.linspace(.2, .8, 8):
        left, right = (1-y)*corners[:2] + y*corners[2:]
        for x in np.linspace(.2, .8, 8):
            col, row = np.rint((1-x)*left + x*right).astype(int)
            if 0 <= row < h and 0 <= col < w:
                pixels.append(frame[row, col])
    if len(pixels) < 32:
        return None
    lab = cv2.cvtColor(np.array(pixels)[:, None, :], cv2.COLOR_BGR2LAB)[:, 0]
    return np.percentile(lab, [20, 50, 80], axis=0)


def match_people(tracks, detections, t):
    if not tracks or not detections:
        return {}
    people = list(tracks)
    # Each detection may choose its own new ID at unit cost.
    costs = np.ones((len(detections), len(people) + len(detections)))
    for col, person in enumerate(people):
        tr = tracks[person]
        dt = t - tr["time"]
        predicted = tr["torso"] + tr["velocity"] * min(dt, .35)
        size = np.linalg.norm(np.ptp(tr["torso"], axis=0))
        gate = max(.09, size * .8) + min(dt, .4) * .35
        for row, (torso, _, _, look) in enumerate(detections):
            motion = np.linalg.norm(torso - predicted, axis=1).mean() / gate
            color = None
            if look is not None and tr["look"] is not None:
                color = np.linalg.norm(look - tr["look"], axis=1).mean()
            cost = 2.
            if dt <= 1 and motion < 1.4:
                cost = motion if color is None else .65*motion + .35*color/32
            elif color is not None and color < 20:
                cost = .45 + .40*color/20 + .12*min(motion, 3)/3
            costs[row, col] = cost
    rows, cols = linear_sum_assignment(costs)
    return {r: people[c] for r, c in zip(rows, cols)
            if c < len(people) and costs[r, c] < 1}


def poses(path, model, confidence):
    cap = cv2.VideoCapture(str(path))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not cap.isOpened() or not 0 < fps < 1000:
            raise ValueError("Cannot read the video codec or frame rate.")
        duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
        options = vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_buffer=model.read_bytes()), num_poses=6, min_pose_detection_confidence=confidence, running_mode=vision.RunningMode.VIDEO)
        with vision.PoseLandmarker.create_from_options(options) as detector:
            index, next_sample = 0, 0
            while cap.grab():
                t = index / fps
                index += 1
                if t < next_sample:
                    continue
                next_sample += 1 / HZ
                ok, frame = cap.retrieve()
                if not ok:
                    raise ValueError("Cannot decode frame.")
                h, w = frame.shape[:2]
                if w > 960:
                    frame = cv2.resize(frame, (960, round(h*960/w)))
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                result = detector.detect_for_video(image, round(t*1000))
                detections = []
                for selected in result.pose_landmarks:
                    pose = None
                    joints = [selected[i] for i in (11,12,13,14,15,16,23,24,25,26,27,28)]
                    if sum(p.visibility >= .5 for p in joints) >= 9:
                        xy = np.array([[p.x*w/h,p.y] for p in joints])
                        hip = xy[6:8].mean(0)
                        scale = np.linalg.norm(xy[:2].mean(0)-hip)
                        if scale > .01:
                            pose = (xy-hip)/scale
                    landmarks = [[round(j.x, 5), round(j.y, 5), round(j.visibility, 3)] for j in selected]
                    torso = np.array([[selected[i].x*w/h, selected[i].y] for i in (11,12,23,24)])
                    detections.append((torso, pose, landmarks, clothing(frame, selected)))
                yield t, duration, detections
            if index == 0:
                raise ValueError("No readable video frames.")
    finally:
        cap.release()

def descriptor(seq):
    a = np.stack(seq)
    return np.concatenate([a.mean(0), a.std(0), np.abs(np.diff(a,axis=0)).mean(0)]).ravel()

def analyze(path, model=MODEL, confidence=.5):
    with np.load(HERE/'reference.npz') as bank:
        vectors, classes = bank['vectors'], bank['classes']
    tracks = {}
    next_id = 1
    for t, duration, detections in poses(path, model, confidence):
        assigned = match_people(tracks, detections, t)
        observations = {}
        for i, (torso, pose, landmarks, look) in enumerate(detections):
            person = assigned.get(i)
            if person is None:
                person = next_id
                next_id += 1
                tracks[person] = dict(history=deque(maxlen=6), label=None, look=None, velocity=np.zeros(2))
            tr = tracks[person]
            if look is not None:
                tr["look"] = look if tr["look"] is None else .9*tr["look"] + .1*look
            if "time" in tr and t - tr["time"] > 1:
                tr["history"].clear()
                tr["label"] = None
                tr["velocity"] = np.zeros(2)
            elif "time" in tr:
                speed = (torso - tr["torso"]).mean(0) / max(.001, t - tr["time"])
                tr["velocity"] = .5 * tr["velocity"] + .5 * speed
            tr.update(time=t, torso=torso)
            observations[person] = (pose, landmarks)
        active = {k: tr for k, tr in tracks.items() if t - tr["time"] <= 1}
        if not active:
            yield dict(time=round(t,3), duration=duration, empty=True)
        for person, tr in active.items():
            p, landmarks = observations.get(person, (None, []))
            history = tr["history"]
            label, distance = "Pose unavailable", None
            if p is None:
                history.clear()
            else:
                history.append(p)
                label = "Collecting poses"
                if len(history) >= 3:
                    v = descriptor(history)
                    flipped = np.array(history)[:,[1,0,3,2,5,4,7,6,9,8,11,10]].copy()
                    flipped[:,:,0] *= -1
                    distances = np.minimum(np.abs(vectors-v).mean(1), np.abs(vectors-descriptor(flipped)).mean(1))
                    idx = distances.argmin()
                    distance = round(float(distances[idx]),3)
                    label = LABELS[classes[idx]] if distance < .34 else "No matching reference"
            yield dict(person=person, landmarks=landmarks, time=round(t,3), duration=duration,
                       label=label, distance=distance, change=label != tr["label"])
            tr["label"] = label
