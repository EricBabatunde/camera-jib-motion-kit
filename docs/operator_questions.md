# Questions for someone who has operated the church camera jib

We are designing a motor kit that will move the jib's long arm left-right and up-down, with smooth control and a hand-operation mode that always works. We have built a 3D model of the jib from phone videos, but some things only someone who has used it can tell us. Short answers are fine, and "don't know" is a useful answer too. Photos help a lot.

## A. Up and down movement

1. If you raise the camera end and let go of the arm, what happens?
   (a) it swings back down towards level, (b) it stays where you left it, (c) it keeps going up or down.
2. How hard is it to hold the camera end at its highest point: light, moderate, or heavy?
3. When the crew sets up, do they balance the arm by adding or removing weight plates until it feels neutral? If so, is the arm level while they do it, or angled?
4. How low and how high do you normally take the camera during a service? For example: "down to about head height, up to about the balcony".
5. Is there a stop at the top or bottom of the movement?
6. There is a round plate about 15 cm across beside the pivot, with a knob on the upright next to it. What is it? Is it a lock or brake for the up-and-down movement? Do you use it during services?

## B. Left and right movement

7. How far do you swing the arm left and right during a service? Does it ever go more than half a turn either way?
8. Is there a lock or a stiffness adjustment for the left-right swing?
9. What is the fastest move you make live? For example: "about 5 seconds to swing from one side of the stage to the other".

## C. Camera end

10. What are the make and model of the remote head and the camera? A photo of their labels is enough.
11. Do you know their weight together, or the weight of any part?
12. How do you control the head (pan, tilt and zoom), and what controller do you use? A photo is enough.

## D. Weights and arm

13. How many weight plates are on the back end, and what is written on them (kg or lb)? A close-up photo of one plate is ideal.
14. How many sections does the arm come apart into, and roughly how heavy is each one?
15. Does the arm length change between events (some sections added or removed)?
16. Is there a brand name or model anywhere on the jib?
17. How does the camera head stay level when the arm goes up and down (cables, rods)? Does it ever need adjusting?

## E. How it is used

18. During a service, where does the operator stand, and what do they hold (a rear handle, the arm itself)?
19. Do people walk or stand near the weight end during services?
20. Where does power come from at the jib, and how many sockets are there?
21. Any problems you have noticed: drifting, wobble at the camera end, noises, things that come loose?

## F. Photos (if possible)

- Both sides of the pivot, showing the round plate and the knob.
- One weight plate, close up, with its label.
- The labels on the remote head and the camera.
- The back end of the arm (the end plate and the bars the weights sit on).
- A joint between two arm sections.
- Where the levelling cables or rods end, at the pivot and at the camera end.
- The top of the tripod where the arm turns left and right: the top surface and underneath, so we can see whether the centre of the turning part can be reached (for a position sensor).

---

## For the project team: how each answer is used (not for the operator)

| Q | Model parameter | Current value and tag | Where it is used |
|---|---|---|---|
| 1, 2 | Counterweight hang below the axis, h; CoG offset; pendulum torque | h = 260 mm (range 70–460) `[calculated from grade D]`; swing back assumed (user, 2026-12-21) | P3-3 τ_g; P3-4 tilt sizing; R19 power-off swing |
| 3 | Balance angle θ0 | Level assumed (the larger-torque case) | P3-3, P3-4 |
| 4, 5 | Tilt soft limits; mechanical stops | −5° to +33° (user choice inside −9.0/+38.4 geometric) | operating.yaml; D-12; firmware limits |
| 6 | The 150 mm disc: tilt lock (C2) | Tilt lock `[assumed: user judgement]` | D-08 sector placement; D-12 brake |
| 7, 8 | Pan range; pan lock and drag | ±170° `[assumed]` | D-13; pan friction τ_f |
| 9 | Tip speed and acceleration | 1 m/s, 0.5 m/s² `[assumed]` | P3-4 speeds and torque |
| 10–12 | Head and camera mass and envelope | 10 kg (6–15) `[assumed]`; 390 × 510 mm (D) | J, CW balance, O4 |
| 13 | Counterweight mass | 60–120 kg (D); the model needs ≈ 127 | P3-3 balance test |
| 14–16 | Boom mass, section count, L_f | 48 kg aluminium `[assumed]`; L_f 9720 (D) | J, τ |
| 17 | Levelling geometry | Unmeasured | SA5 model; levelling check |
| 18, 19 | Operator position; crush zone | Rear handle `[assumed]` | Manual override force; R18 |
| 20 | Mains availability (A-09) | Assumed available | D-11 |
| 21 | Friction, compliance, wobble | τ_f 20 N·m `[assumed]` | P3-4; R6 |
| Photo: tripod top | Pan-axis centre access | Unknown | P3-6 sensing: on-axis pan encoder or coarse+fine |
