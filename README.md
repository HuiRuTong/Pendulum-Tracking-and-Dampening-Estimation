# Pendulum-Tracking-and-Dampening-Estimation
OpenCV code used for tracking the angle of a pendulum and estimating its dampening coefficient.


## Tracking Pendulum Motion
[track.py](./track.py) uses OpenCV's background subtraction to isolate the pendulum's string as a foreground object. A line with slope $\frac{dy}{dx}$ is then formed using this object and the corresponding pendulum angle is given by $\tan^{-1} \left(\frac{dx}{dy}\right)$.

1. Angles are logged with their respective times inside [Logs/](./Logs)
2. A gif of the pendulum angle as a function of time is also compiled and saved inside [Trajectories/](./Trajectories)


## Estimating Dampening Coefficient (WIP)
[solve.py](./solve.py) uses SciPy's least squares optimizer to approximate the value of the pendulum's dampening coefficient. This is done by solving the 2nd order differential equation of motion for a pendulum whose damping force is proportional to its velocity.

1. Approximate value of the dampening coefficient and offset are printed
2. A graph of the pendulum angle as a function of time computed using the approximate values above is saved inside [Figs/](./Figs)


## Examples (WIP)
A couple examples of pendulum recordings and their respective outputs are inside the aforementioned folders.


## Usage
Pretty straightforward, just download the Python scripts and run them with the required args. You may have to create the folders here on your own device.

For optimal results, ensure your recording of the pendulum has a high-contrast background and **only** contains the string and not the bob as it may influence OpenCV's line-fitting.
