import cv2
import mediapipe as mp

mp_pose = mp.solutions.pose

def main():
    cap = cv2.VideoCapture(0)

    with mp_pose.Pose(min_detection_confidence=0.5,
                      min_tracking_confidence=0.5) as pose:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)  # mirror webcam
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb_frame)

            if results.pose_landmarks:
                h, w, _ = frame.shape

                # Mirror landmarks with depth
                mirrored_landmarks = []
                for lm in results.pose_landmarks.landmark:
                    x = int((1 - lm.x) * w)
                    y = int(lm.y * h)
                    z = lm.z  # depth info
                    mirrored_landmarks.append((x, y, z))

                # Draw connections with thickness based on depth
                for connection in mp_pose.POSE_CONNECTIONS:
                    start_idx, end_idx = connection
                    x1, y1, z1 = mirrored_landmarks[start_idx]
                    x2, y2, z2 = mirrored_landmarks[end_idx]

                    # Thickness depends on average depth (closer = thicker)
                    depth = (z1 + z2) / 2
                    thickness = max(1, int(8 - depth * 5))  

                    cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 255), thickness)

                # Draw landmarks as bigger circles with depth effect
                for x, y, z in mirrored_landmarks:
                    radius = max(3, int(8 - z * 5))  
                    cv2.circle(frame, (x, y), radius, (0, 255, 0), -1)

            cv2.imshow("3D-Like Mirrored Skeleton", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
