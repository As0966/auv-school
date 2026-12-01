# Lesson 1.1: Every underwater robot, explained

Video: DepthLoop, The AUV School, lesson 1.1 (YouTube, @DepthLoopAUV).

The lesson meets the three families of underwater robots and then measures why their shapes differ:

| Family | Connected by | Moves with | Made to |
| --- | --- | --- | --- |
| ROV (remotely operated vehicle) | a tether (power down, video up) | many thrusters, a pilot | work in one place |
| AUV (autonomous underwater vehicle) | nothing: own battery, own plan | one propeller and fins | travel and survey |
| Underwater glider | nothing | changing buoyancy and wings, no propeller | stay at sea for weeks |

## Run it

```bash
pip install -e .                                   # from the repository root
python episodes/L1-01-vehicle-types/run.py         # prints the comparison
python episodes/L1-01-vehicle-types/run.py --plot  # also saves drag.png (needs matplotlib)
```

## What it prints (the numbers used in the video)

- Thrust directions: the hover robot can push in **6 of 6** directions, the torpedo in **1 of 6** (forward).
- The same steady **10 N push for 30 s** from rest: hover robot **18.7 m**, torpedo **49.2 m** (2.6 times as far).
- Thrust power to cruise at **1.5 m/s**: hover robot **70.4 W**, torpedo **9.9 W** (about 7 times less).

Both vehicles have illustrative parameters from the school's simple model (`auvschool/vehicles/`), not a real product. Only the forward equation of the model is used for the push test; the torpedo's fins are not modelled yet.

## Homework

Change the hover robot's push from 10 N to 20 N in `run.py` (the `PUSH` constant). Does it now beat the torpedo's 49.2 m? Why not, and what would it cost in power?

## The visuals

The 3D scenes in the video are made with the scripts in [`visuals/`](../../visuals/), with Blender 4.2. The push-test animation is driven by this episode's `coast()` results.
