import cv2 as cv
import mediapipe as mp
import math
import os
import time
from PIL import ImageFont, ImageDraw, Image
import numpy as np


fluidsynth_bin = r"D:\fluidsynth-v2.5.5-win10-x64-cpp11\bin"

os.add_dll_directory(fluidsynth_bin)
os.environ["PATH"] = fluidsynth_bin + os.pathsep + os.environ["PATH"]
import fluidsynth

fs = fluidsynth.Synth()
fs.start(driver="dsound")

sfid = fs.sfload(
    r"D:\opencv\mediapipe\music_wheel\GeneralUser-GS.sf2"
)

fs.program_select(0, sfid, 0, 89)

def turn_off(current_playing_notes):
    for note in current_playing_notes:
        fs.noteoff(0,note)
    

BaseOptions=mp.tasks.BaseOptions
HandLandmarker=mp.tasks.vision.HandLandmarker
HandLandmarkerOptions=mp.tasks.vision.HandLandmarkerOptions
HandLandmarkerResults=mp.tasks.vision.HandLandmarkerResult
VisionRunningMode=mp.tasks.vision.RunningMode
center_x=240
center_y=400
radius=190
center_x2=1000
dead_zone_radius=100
text_radius=int(radius*0.85)
options=HandLandmarkerOptions(base_options=BaseOptions(model_asset_path=r"D:\opencv\mediapipe\hand_landmarker.task"),
                              running_mode=VisionRunningMode.VIDEO,num_hands=2,min_hand_detection_confidence=0.5,
                              min_hand_presence_confidence=0.5,min_tracking_confidence=0.5)

font_large = ImageFont.truetype("segoeui.ttf", 60)
font_small = ImageFont.truetype("segoeui.ttf", 28)
melody_color = (30, 150, 255)      # orange (BGR)
chord_color = (230, 80, 170)       # purple/magenta (BGR)

wheel_bg_color         = (45, 45, 45)      # dark grey disc background
wheel_border_color     = (90, 90, 90)      # subtle rim tone (unused draw kept as-is below)
melody_line_color      = (190, 190, 190)   # light grey divider lines
melody_highlight_color = melody_color      # active note sector highlight (orange)
melody_text_color      = (0,0, 255)   # white note labels
chord_line_color       = (190, 190, 190)   # light grey divider lines
chord_highlight_color  = chord_color       # active chord sector highlight (purple)
chord_text_color       = (0,0,255)   # white chord labels
finger_point_color     = melody_color      # fallback fingertip marker fill
dead_zone_color        = (15, 15, 15)      # near-black center well
stop_text_color        = (230, 230, 230)   # light grey "OFF" label

capture=cv.VideoCapture(0)
capture.set(cv.CAP_PROP_FRAME_WIDTH, 1280)
capture.set(cv.CAP_PROP_FRAME_HEIGHT, 720)
landmarks=[8,12,16,20]
previous_interval_sector = None
notes = [ "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B" ]
chords=["maj","m","maj7","m7","7","sus2","sus4","dim","aug","5"]
current_note = None
previous_sector = -1
candidate_sector=-1
candidate_count=0
required_frame=3
interval_sector=None
midi_notes = [
60,61,62,63,
64,65,66,67,
68,69,70,71
]
current_playing_notes=[]
intervals = [
    [0, 4, 7],       # maj
    [0, 3, 7],       # m
    [0, 4, 7, 11],   # maj7
    [0, 3, 7, 10],   # m7
    [0, 4, 7, 10],   # 7
    [0, 2, 7],       # sus2
    [0, 5, 7],       # sus4
    [0, 3, 6],       # dim
    [0, 4, 8],       # aug
    [0, 7]           # 5
]
last_play_time=0
repeat_delay=0.5
with HandLandmarker.create_from_options(options) as landmarker:

    # cv.namedWindow("Hand Detection", cv.WND_PROP_FULLSCREEN)
    # cv.resizeWindow("Hand Detection", 640, 360)
    
    while True:
        count=0
        ret,frame=capture.read()

        if not ret:
            break

        frame=cv.flip(frame,1)
        rgb=cv.cvtColor(frame,cv.COLOR_BGR2RGB)
        mp_image=mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb)
        timestamp_ms=int(time.time()*1000)

        result=landmarker.detect_for_video(mp_image,timestamp_ms)
        
        overlay=frame.copy()
        cv.circle(overlay,(center_x,center_y),radius=radius,color=wheel_bg_color,thickness=-1, lineType=cv.LINE_AA)
        cv.circle(overlay,(center_x2,center_y),radius=radius,color=wheel_bg_color,thickness=-1, lineType=cv.LINE_AA)
        # for angle in range(0,360,30):
        #     end_x = int(center_x + radius * math.cos(math.radians(angle)))
        #     end_y = int(center_y + radius * math.sin(math.radians(angle)))
        #     cv.line(overlay,(center_x,center_y),(end_x,end_y),(255,0,0),thickness=6)
             
        if(len(result.hand_landmarks)==0):
            if current_note is not None:
                turn_off(current_playing_notes)
                current_note=None
                candidate_sector = -1
                candidate_count = 0
                previous_sector=-1
                current_playing_notes=[]
                interval_sector=None
        else:
             left_hand=None
             right_hand=None
             for i in range(len(result.hand_landmarks)):
                 label=result.handedness[i][0].category_name
                 #print(label)
                 if label=="Left":
                    right_hand=result.hand_landmarks[i]
                 elif label=="Right":
                    left_hand=result.hand_landmarks[i]
             if right_hand is not None:
                 x2=int((right_hand[8].x)*frame.shape[1])
                 y2=int(right_hand[8].y*frame.shape[0])
             

                 finger_extended2=right_hand[8].y<right_hand[5].y-0.03
                 if finger_extended2:
                    cv.circle(frame,(x2,y2),radius=22,color=(255,255,255),thickness=3, lineType=cv.LINE_AA)
                    cv.circle(frame,(x2,y2),radius=18,color=chord_highlight_color,thickness=-1, lineType=cv.LINE_AA)
                    x_val2=x2-center_x2
                    y_val2=y2-center_y
                    degree2=math.degrees(math.atan2(y_val2,x_val2))
                    if(degree2<0):
                        degree2+=360
                    dist2=math.hypot(x_val2,y_val2)
                    if dead_zone_radius <= dist2 <= radius:

                        interval_sector = int(degree2 // 36)

                        # Always draw selected chord
                        cv.ellipse(
                            overlay,
                            (center_x2, center_y),
                            (radius, radius),
                            0,
                            interval_sector * 36,
                            (interval_sector + 1) * 36,
                            chord_highlight_color,
                            thickness=-1
                        )

                        cv.line(overlay,(center_x2,center_y),(x2,y2),chord_highlight_color,thickness=3, lineType=cv.LINE_AA)
                        cv.putText(overlay,str(chords[interval_sector]),(x2+30,y2-10),cv.FONT_HERSHEY_COMPLEX,1.4,chord_highlight_color,thickness=3)

                        # Only rebuild if chord actually changed
                        if interval_sector != previous_interval_sector:

                            

                            if current_note is not None:

                                turn_off(current_playing_notes)

                                current_playing_notes = []

                                for interval in intervals[interval_sector]:
                                    current_playing_notes.append(current_note + interval)

                                for note in current_playing_notes:
                                    fs.noteon(0, note, 100)

                                last_play_time = time.time()
                            previous_interval_sector = interval_sector

                    else:
                        interval_sector = None
                        previous_interval_sector = None
             else:
                if interval_sector is not None:

                    interval_sector = None
                    previous_interval_sector = None

                    if current_note is not None:

                        turn_off(current_playing_notes)

                        current_playing_notes = [current_note]

                        fs.noteon(0, current_note, 100)

                        last_play_time = time.time()
             if left_hand is not None:
                 x = int((left_hand[8].x) * frame.shape[1])
                 y = int(left_hand[8].y * frame.shape[0])
                 finger_extended=left_hand[8].y<left_hand[5].y-0.03
                 if finger_extended:
                    cv.circle(
                    frame,
                    (x, y),
                    radius=22,
                    color=(255,255,255),
                    thickness=3, lineType=cv.LINE_AA
                )
                    cv.circle(
                    frame,
                    (x, y),
                    radius=18,
                    color=melody_highlight_color,
                    thickness=-1, lineType=cv.LINE_AA
                )
                    x_val=x-center_x
                    y_val=y-center_y
                    degree=math.degrees(math.atan2(y_val,x_val))
                    if(degree<0):
                        degree+=360
                    #cv.putText(frame,str(degree),(x,y),cv.FONT_HERSHEY_COMPLEX,3,(0,255,0),2)
                    dist=math.hypot(x_val,y_val)
            
                    if(dead_zone_radius<=dist<=radius):
                        sector=int(degree//30)
                        draw_sector=int(degree//30)
                        if sector == previous_sector:
                            candidate_sector = -1
                            candidate_count = 0


                        else:

                            if candidate_sector == sector:
                                candidate_count += 1
                            else:
                                candidate_sector = sector
                                candidate_count = 1

                            if candidate_count >= required_frame:
                                

                                if current_note is not None:
                                    turn_off(current_playing_notes)
                                    current_note=None
                                    candidate_sector = -1
                                    candidate_count = 0
                                    previous_sector=-1
                                    current_playing_notes=[]
                                    previous_interval_sector=None
                            # Play new chord
                                current_note = midi_notes[sector]
                                if interval_sector is None:
                                    fs.noteon(0,current_note,100)
                                    current_playing_notes=[current_note]
                                    last_play_time=time.time()
                                else:
                                    chords_play=intervals[interval_sector]
                                    current_playing_notes=[]
                                    for val in chords_play:
                                         current_playing_notes.append(current_note+val)
                                    last_play_time=time.time()
                                    for val in current_playing_notes:
                                        fs.noteon(0,val,100)
            

                                previous_sector = sector

                                # Reset candidate
                                candidate_sector = -1
                                candidate_count = 0
                                
                        cv.line(overlay,(center_x,center_y),(x,y),melody_highlight_color,thickness=3, lineType=cv.LINE_AA)

                        cv.ellipse(overlay,(center_x,center_y),(radius,radius),0,sector*30,(sector+1)*30,melody_highlight_color,thickness=-1)

                        cv.putText(overlay,str(notes[sector]),(x+30,y-10),cv.FONT_HERSHEY_COMPLEX,1.4,melody_highlight_color,thickness=3)
                    else:
                            if current_note is not None:
                                turn_off(current_playing_notes)
                                current_note=None
                                candidate_sector = -1
                                candidate_count = 0
                                previous_sector=-1
                                current_playing_notes=[]
                 else:
                     if current_note is not None:
                                    turn_off(current_playing_notes)
                                    current_note=None
                                    candidate_sector = -1
                                    candidate_count = 0
                                    previous_sector=-1
                                    current_playing_notes=[]
                
        for angle in range(0,360,30):
            end_x = int(center_x + radius * math.cos(math.radians(angle)))
            end_y = int(center_y + radius * math.sin(math.radians(angle)))
            # start_x=int(center_x+dead_zone_radius*math.cos(math.degrees(angle)))
            # start_y=int(center_y+dead_zone_radius*math.sin(math.degrees(angle)))
            cv.line(overlay,(center_x,center_y),(end_x,end_y),melody_line_color,thickness=6)
            sector=int(angle//30)
            middle_angle=angle+15
            middle_x=int(center_x+radius*math.cos(math.radians(middle_angle)))
            middle_y=int(center_y+radius*math.sin(math.radians(middle_angle)))
            cv.putText(overlay,str(notes[sector]),(middle_x,middle_y),cv.FONT_HERSHEY_COMPLEX,1,melody_text_color,thickness=4)
            # for j in range(0,len(result.hand_landmarks)):
            #     for i in landmarks:
            #             if(result.hand_landmarks[j][i].y<result.hand_landmarks[j][i-1].y<result.hand_landmarks[j][i-2].y<result.hand_landmarks[j][i-3].y):
            #                 count+=1
            # cv.putText(frame,"count: "+str(count),(100,100),cv.FONT_HERSHEY_COMPLEX,1,(0,255,0),1)
        for angle in range(0,360,36):
            end_x=int(center_x2+radius*math.cos(math.radians(angle)))
            end_y=int(center_y+radius*math.sin(math.radians(angle)))
            cv.line(overlay,(center_x2,center_y),(end_x,end_y),chord_line_color,thickness=4)
            middle_angle=angle+18
            sector_interval=int(angle//36)
            middle_x=int(center_x2+radius*math.cos(math.radians(middle_angle)))
            middle_y=int(center_y+radius*math.sin(math.radians(middle_angle)))
            cv.putText(overlay,str(chords[sector_interval]),(middle_x-30,middle_y+15),cv.FONT_HERSHEY_COMPLEX,1,chord_text_color,thickness=4)
        cv.circle(overlay,(center_x2,center_y),radius=dead_zone_radius,color=dead_zone_color,thickness=-1, lineType=cv.LINE_AA)
        cv.circle(overlay,(center_x,center_y),radius=dead_zone_radius,color=dead_zone_color,thickness=-1, lineType=cv.LINE_AA)
        cv.putText(overlay,"OFF",(center_x-55,center_y+15),cv.FONT_HERSHEY_COMPLEX,1.5,stop_text_color,thickness=4)
        cv.putText(overlay,"OFF",(center_x2-55,center_y+15),cv.FONT_HERSHEY_COMPLEX,1.5,stop_text_color,thickness=4)
        frame=cv.addWeighted(frame,0.5,overlay,0.5,0)
        cv.imshow("Hand Detection", frame)
        


        if cv.waitKey(1) & 0xFF == ord('d'):
            break

capture.release()
cv.destroyAllWindows()