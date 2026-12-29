import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
import matplotlib.pyplot as plt
import os
import argparse

G = 9.81
INIT_ANGLE = 0.15

def ode(t, theta, b, m):
    """
        The 2nd order ode, rewritten as two
        coupled 1st order odes
    """
    # x' = y
    # y'= -b/ml y - g/l sin(x)
    return [theta[1], -b/(m*l)*theta[1] - G/l*np.sin(theta[0])]

""" Obligatory args """
parser = argparse.ArgumentParser()
parser.add_argument("file", type=str)
parser.add_argument("mass", type=float)     # Can be in g since the units of b cancel it out
parser.add_argument("length", type=float)   # In metres
parser.add_argument("decay", type=float)    # Time it takes for the amplitude to halve
args = parser.parse_args()

log = open(args.file, "r")
m = args.mass
l = args.length
t = []
theta = []

""" Grab values from log file """
log.readline()
for line in log:
    time, angle = line.split("\t")
    t.append(float(time))
    theta.append(float(angle))
t = np.array(t)
theta = np.array(theta)

def loss(p):
    """
        Quantifies how far away the approximated curve is from the experimental one

        Originally, I had split this into two separate errors: amplitude & frequency
        But it turns out that literally just subtracting the two curves 
        is the best loss function
    """
    b, offset = p
    sol = solve_ivp(ode, [t[0], t[-1]], [theta[0] - offset, 0],
                    t_eval=t, args=(b, m), rtol=1e-9, atol=1e-12)
    return sol.y[0] + offset - theta

b0 = 2*m*l*np.log(2)/args.decay
c0 = np.mean(theta)
fit = least_squares(loss, [b0, c0], bounds=([0, -INIT_ANGLE-np.abs(c0)], [np.inf, INIT_ANGLE+np.abs(c0)]), x_scale=[b0, np.abs(c0)])
b, c = fit.x

approx_sol = solve_ivp(ode, [t[0], t[-1]], [theta[0] - c, 0], t_eval=t, args=(b, m), rtol=1e-9, atol=1e-12).y
approx_theta = approx_sol[0, :] + c
# approx_omega = approx_sol[1, :]
print(b, c)

""" Plots for comparison """
fig, ax = plt.subplots(1, 1)
ax.set_xlabel("Time / s")
ax.set_ylabel("Angle / rad")
ax.set_ylim(-INIT_ANGLE, INIT_ANGLE)

ax.plot(t, theta, color="blue" ,label="Actual")
ax.plot(t, approx_theta, color="red", label="Approx")

plt.legend()
plt.savefig("./Figs/"+os.path.splitext(os.path.basename(args.file))[0]+".png")
plt.show()