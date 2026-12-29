import cv2 as cv
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as anim
import argparse
import os

"""
    This thing takes like 10 years to close because it needs to compile the
    animation into a gif and also do a bunch of cleanup stuff.
    
    To avoid cluttering up the screen, I've opted to close the videos, but
    Matplotlib will still be open. DO NOT CLOSE IT.
    
    If you force close it, none of the files will save.
    So don't do that.
"""

INIT_ANGLE = 10*np.pi/180
T_RANGE = 150     # How many points to plot at once; T_RANGE / fps = time elapsed

""" Get filepath to video """
parser = argparse.ArgumentParser()
parser.add_argument("file", type=str)
args = parser.parse_args()

""" Get video properties """
vid = cv.VideoCapture(cv.samples.findFileOrKeep(args.file))
width = vid.get(cv.CAP_PROP_FRAME_WIDTH)
height = vid.get(cv.CAP_PROP_FRAME_HEIGHT)
fps = vid.get(cv.CAP_PROP_FPS)
name = os.path.splitext(os.path.basename(args.file))[0]

if not vid.isOpened():
    print("Invalid filename")
    exit(0)

bgsub = cv.createBackgroundSubtractorKNN()

""" Matplot Stuff"""
fig, ax = plt.subplots(1, 1, figsize = (4, 4))
mngr = plt.get_current_fig_manager()
mngr.window.wm_geometry("+600+500")
writer = anim.PillowWriter(fps=fps)     # To save each frame as an animation
                                        # Done this way because idk if opencv plays nice w/ FuncAnim & would rather not find out

plt.ion()
ax.set_xlabel("Time / s")
ax.set_ylabel("Angle / rad")
ax.set_ylim(-INIT_ANGLE, INIT_ANGLE)
writer.setup(fig, "./Trajectories/"+name+".gif")

t = [0]
theta = [INIT_ANGLE]
data, = ax.plot(t[0], theta[0])
plt.show(block=False)

log = open("./Logs/"+name+".txt", "w")
log.write(f"Time (s)\tAngle (rad)\n")
log.write(f"{t[-1]:.6f}\t{theta[-1]: .6f}\n")

""" Background Removal & Line Fitting """
t_0 = 0     # Index value of the first t to be plotted
while True:
    ret, frame = vid.read()
    if frame is None:
        break

    fg = bgsub.apply(frame)
    contours, _ = cv.findContours(fg, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    if contours:
        [d_x, d_y, x_0, y_0] = cv.fitLine(max(contours, key=cv.contourArea), cv.DIST_L2, 0, 0.01, 0.01).flatten()
        # parametric form: x_0 + d_xt
    
    t.append(t[-1] + 1 / fps)
    if np.isclose(d_y, 0):
        theta.append(np.pi / 2)
    else:
        theta.append(np.arctan(d_x / d_y))

    if len(t) > T_RANGE:
        t_0 += 1
        ax.set_xlim(t[t_0], t[t_0+T_RANGE-1])
    else:
        ax.set_xlim(t[0], t[-1])
    data.set_data(t, theta)

    log.write(f"{t[-1]:.6f}\t{theta[-1]: .6f}\n")

    cv.line(frame, (int(x_0-d_x*1000), int(y_0-d_y*1000)),
            (int(x_0+d_x*1000), int(y_0+d_y*1000)), (0, 0, 255), 3)
    # cv.line(frame, (int(width/2), 0), (int(width/2), int(height)), (0, 0, 255), 3) # Reference line
    cv.rectangle(frame, (0, 0), (80, 20), (255, 255, 255), -1)
    cv.rectangle(frame, (0, 0), (80, 20), (0, 0, 0), 2)
    cv.putText(frame, str(np.round(theta[-1]*180/np.pi, 2)), (15, 15),      # This is in degrees solely because
               cv.FONT_HERSHEY_SIMPLEX, 0.5 , (0, 0, 0))                    # I'm not good with radians'

    cv.imshow("Recorded", frame)
    cv.moveWindow("Recorded", 250, 150)
    cv.imshow("Foreground", fg)
    cv.moveWindow("Foreground", 800, 150)
    
    plt.draw()
    writer.grab_frame()
    plt.pause(0.01)

    if cv.waitKey(1) == 'q':
        break
cv.destroyAllWindows()
writer.finish()
plt.ioff()