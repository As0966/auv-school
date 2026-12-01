# Lesson 1.2: Why underwater robots flip

Video: DepthLoop, The AUV School, lesson 1.2 (YouTube, @DepthLoopAUV).

The lesson uses the **published, experimentally identified parameters of the BlueROV2 Heavy**
(von Benzon et al. 2022, open access, CC BY 4.0) in the school's 6-DOF model:
`auvschool/vehicles/bluerov2.py`.

## What you learn
1. The two forces on a submerged robot: weight $W = mg$ at the centre of gravity G, and buoyancy $B = \rho g \nabla$ at the centre of buoyancy.
2. The righting moment: $k = z_G W - z_B B$ (z down) and $M = -k\sin\varphi$. Positive $k$ rights the robot, negative $k$ flips it. For small angles the robot rolls like a pendulum with period $T = 2\pi\sqrt{I/k}$.
3. How a bolt-on part moves both centres, and how to fix a top-heavy robot with foam up high and ballast down low.

## Run it
```bash
pip install -e .                                   # from the repository root
python episodes/L1-02-buoyancy/run.py              # prints k, net buoyancy and the release results
python episodes/L1-02-buoyancy/run.py --plot       # roll.png
python episodes/L1-02-buoyancy/run.py --csv        # roll.csv for your own plots
pytest tests/test_bluerov2.py                      # checks the worked examples from the video
```

## The numbers in the video
| Case | k (N·m/rad) | Net buoyancy (N) | Result (thrusters off) |
|---|---|---|---|
| BlueROV2 Heavy as published | +1.32 | −1.0 | released at 60°, upright after 4.8 s |
| + 2 kg light bar, 20 cm above | −1.82 | −16.7 | nudged 5°, past 90° at 3.5 s, upside down, sinks 5 m → 9.6 m in 20 s |
| + foam on top + 0.3 kg lead below | +2.21 | −1.2 | released at 60°, upright after 5.4 s |

Worked example: $k = 0 - (-0.01)(131.6) = 1.32$ N·m/rad; at 30° the moment is $1.32 \sin 30° = 0.66$ N·m; roll period $2\pi\sqrt{0.449/1.32} \approx 3.7$ s.
The light bar, foam and lead are example parts (numbers in `run.py`). The torpedo fleet check uses the school's illustrative torpedo, not a real product.

## Homework
A robot weighs 100 N and its centre of gravity is 2 cm below its centre of buoyancy. What righting moment does it feel at 20° of roll? Then change the light bar's height in `run.py` and find the height at which k becomes zero.

## Free references
1. OpenStax, *University Physics Volume 1*, §14.4 Archimedes' Principle and Buoyancy (free, CC BY): https://openstax.org/books/university-physics-volume-1/pages/14-4-archimedes-principle-and-buoyancy
2. MIT OpenCourseWare 2.700 *Principles of Naval Architecture* (hydrostatics, intact stability): https://ocw.mit.edu/courses/2-700-principles-of-naval-architecture-fall-2014/
3. von Benzon et al. (2022), *An Open-Source Benchmark Simulator: Control of a BlueROV2 Underwater Robot*, J. Mar. Sci. Eng. 10(12):1898: https://doi.org/10.3390/jmse10121898
4. T. I. Fossen, Marine Systems Simulator (free MATLAB/GNU Octave toolbox): https://github.com/cybergalactic/MSS and lecture notes https://wiley.fossen.biz
5. Blue Robotics forum, ballast placement on a BlueROV2 Heavy: https://discuss.bluerobotics.com/t/bluerov2-heavy-kit-ballasts-placement/2513
