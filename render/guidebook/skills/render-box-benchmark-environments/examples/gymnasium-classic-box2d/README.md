# Example: Gymnasium classic control `CartPole-v1` as a Render Box environment package

Source: https://github.com/Farama-Foundation/Gymnasium (MIT, as the repository declares it). Its files were not read for this package. The package is the
`brax` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

The CartPole rule: 1 a step while the pole is within 12 degrees, 0.02 s a step, at most 500 steps, starts within 0.05 of rest.

## Ours, not the original's

The model is the base example's MuJoCo pendulum, not CartPole's own equations (cart 1 kg, pole 0.1 kg, half-length 0.5 m); the action is a continuous force where the original chooses between two pushes of 10 N; the rail is 1 m each way, so the original's 2.4 m bound is never met.

## Leaves out

Pendulum, Acrobot and MountainCar; every Box2D task (BipedalWalker, LunarLander, CarRacing), which no MJCF scene holds.
