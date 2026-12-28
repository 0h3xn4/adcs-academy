# h01.L7 On the hinge

## open | A helicopter that couldn't fly away

[open.1 | normal | Grip et al. 2018, p. 1 and §VIII, p. 14]
In California, there's a steel chamber, twenty five feet wide. Engineers pumped almost all the air out of it, to make it feel like Mars. And inside, they tested a small helicopter that should fly on another planet one day.

[open.2 | normal | Grip et al. 2018, §VIII, p. 14]
But before they let it fly, they didn't let it fly. They bolted it onto a sensor that measures forces. Then they put it on a joint, so that it could roll and pitch, but nothing else. And they shook it with small commands, and wrote down how it answered.

[open.3 | question | -]
They had a mathematical model of the helicopter. They had calculated everything. So why did they need all of that?

[open.4 | normal | Grip et al. 2017, §8.1.2]
Because the machine doesn't read the paper. In these tests, one effect of the wind was about two and a half times stronger than the model had said. With the hardware in front of you, you can measure such a thing, and repair the model. And you find it on the stand, and not in the air.

[open.5 | normal | labs, Module 7, "Goal" | pause]
Today, we do the same. This is the fifth drone lab, and it belongs to Module seven. For the first time, your own controller moves something real. First on a hinge, where the drone can only roll. And then on a small ball, where it can turn in all directions.

[open.6 | normal | hardware guide, "Rules and safety" | pause]
And for the first time, there are propellers on it. So if you haven't seen the second video, the one about safety, please stop here, and watch it first. I mean it. This lab begins with the rules, and not with the fun.

[open.7 | key | labs, Module 7, "Acceptance criteria"]
By the end, you'll know how to wake up the motors safely, and how to check every sign. You'll know how to tune two loops on a stand, step by step. And you'll know what to do when the real drone doesn't agree with your simulation.

## wake | The first time with a battery

[wake.1 | normal | -]
Until now, the drone has lived on a U S B cable. That's a thin straw. Now it gets a battery, and that's a fire hose. If two contacts touch by mistake, the cable just switches off. The battery doesn't.

[wake.2 | normal | labs, Module 7, "Safety rules"]
So before you plug in a battery for the very first time, you take the multimeter. You measure between the two contacts where the battery will go. Is there a connection between them that shouldn't be there? A tiny drop of solder is enough. This test takes ten seconds.

[wake.3 | normal | labs, Module 7, "Safety rules"; Betaflight docs, "Motors Tab"]
The propellers are off, of course. And in your code, there's a limit for the motors. For example, thirty percent, and not more. Whatever your controller wants, it doesn't get more than that. A new controller has the manners of a young dog. You don't take it off the leash on the first day.

[wake.4 | normal | labs, Module 7, "Safety rules"]
Then comes the ritual that you know. You arm, the motors turn, you flip the kill switch, and all four stop. And today, there's more to test. Turn off the remote control. Do the motors stop? Tilt the drone in your hand, beyond the limit that you've chosen. Do they stop?

[wake.5 | question | labs, Module 7, "Safety rules"]
Here's a small trap. For this last test, you need a number that says, now it's too much. Would you take the attitude error? So the difference between where the drone is, and where it should be?

[wake.6 | normal | labs, Module 7, "Safety rules"]
Better not. Imagine that you tell the drone to look in the opposite direction. The error is one hundred and eighty degrees, and nothing is wrong. The drone is level, it's calm, and it only has to turn. So you use the tilt, the angle between the drone and the vertical. That's what decides if it falls.

[wake.7 | key | labs, Module 7, "Safety rules"]
Multimeter, propellers off, a limit for the motors. Then the kill switch, the lost radio, and the tilt. And you do that at every session, not only at the first one.

## signs | Which one is number one?

[signs.1 | normal | labs, Module 7, "Stage 0"]
Now the motors turn, without propellers. And it's time for the most boring and most important part of this lab. The signs.

[signs.2 | normal | -]
Your code thinks in numbers. Motor one, motor two, motor three, motor four. But the drone has corners. Front right, back left. Somewhere between the code and the corner, there's a wire. And nobody guarantees that wire number one goes to corner number one.

[signs.3 | normal | labs, Module 7, "Stage 0"]
So you start them one after the other, very slowly. You say, one, and you look which one turns. Then you look at the direction. In our course, motor one is at the front right, and it turns counter clockwise. You check all four, and you write it down.

[signs.4 | normal | -]
How do you see the direction of something so fast? You stick a small piece of tape on it, like a flag. Or you hold a strip of paper against it, very lightly, and you see to which side it's pulled.

[signs.5 | normal | labs, Module 7, "Stage 0"]
Then comes the mixer, the matrix from the lecture. You take the drone in your hand, and you tell it, stay level. Then you tilt it to the right with your hand. The right side is now too low, so which motors have to speed up?

[signs.6 | normal | labs, Module 7, "Stage 0"]
The ones on the side that should go up. You can hear it, and you can see it in the log. And then you do the same for the other directions, and for the yaw. Each time, you ask yourself first, what do I expect? And only then do you tilt it.

[signs.7 | question | -]
What would happen, if one of these signs were wrong, and you hadn't noticed it?

[signs.8 | normal | -]
You know the story of the rocket whose sensors were mounted upside down. The drone tilts a bit to the right, and the controller pushes it even more to the right. The more it tilts, the harder it pushes. On the stand, it slams against the stop. In the air, you'd have half a second.

[signs.9 | normal | labs, Module 7, "Stage 0"]
And one mistake is still invisible. All the motors turn in the right direction, and all the signs are right. But you've put the wrong propeller on one of them. Then it blows in the wrong direction. No test without propellers can show you that. So before the first run, you look at each one, and you compare its shape with the direction.

[signs.10 | key | labs, Module 7, "Stage 0"]
Number, direction, and mixer, all without propellers. Say what you expect, and then look. And at the end, the shape of each propeller, with your eyes.

## door | A drone like a door

[door.1 | normal | hardware guide, "Test stands before free flight"]
Now the stand. You need a small wooden block, two tiny ball bearings, and a thin steel rod. The rod goes through the drone, from the front to the back. So the drone can roll to the left and to the right. Nothing else. Like a door that lies on its side.

[door.2 | normal | labs, Module 7, "Safety rules"]
The block is screwed or clamped to something heavy. Really fixed, not just held. And now the propellers go on. The glasses go on. Nobody is near the propellers, not even your hand.

[door.3 | question | -]
Before you control anything, you want to know what you have there. How could you weigh the inertia of a drone, so the thing that resists the turning?

[door.4 | normal | labs, Module 7, "Stage 1"]
You push it, and you see how quickly it reacts. You remember it from Module two. A given torque gives a fast turn to something light, and a slow one to something heavy. You know the torque, because your code has ordered it. You see the reaction, because the gyro measures it. So you can calculate what's in between.

[door.5 | normal | labs, Module 7, "Stage 1"]
And in the same picture, you see something else. The reaction doesn't come at once. The motor needs a moment before it's faster. This moment is called the time constant of the motor, and you read it from the same curve. You know from the lecture that it decides how fast your innermost loop can be.

[door.6 | normal | labs, Module 7, "Stage 1"]
There's a practical problem. If you give it a push, the drone turns, and it hits the stop. So you give it a double push. A short one to the right, and at once the same one to the left. The engineers call that a doublet. At the end, the drone has moved a bit, but it's standing still again.

[door.7 | normal | labs, Module 7, "Stage 1"]
And you do that with a very soft controller running, so that it cannot run away between two pushes. But without the part that adds up errors. That part would work against you, because it tries to remove exactly what you want to see.

[door.8 | key | labs, Module 7, "Stage 1"]
On the hinge, there's only one axis. A double push shows you two things at once, the inertia, and the delay of the motor. Now your model has real numbers.

## inner | The inner loop first

[inner.1 | normal | m07.L5]
Now the control. In the lecture, there was a captain and a helmsman. The helmsman is the inner loop. It gets an order, turn with this rate. And it's always the first one that you tune.

[inner.2 | normal | labs, Module 7, "Stage 1"; PX4 Guide, "Multicopter PID Tuning Guide"]
You have your numbers from the simulation. Take half of them. That's the beginning. And then you go up, in small steps. The manual of P X four says it in the same way. Start low, go up by twenty or thirty percent, and near the end only by five or ten.

[inner.3 | question | -]
Why don't you start with the full numbers? You've calculated them, after all.

[inner.4 | normal | PX4 Guide, "Multicopter PID Tuning Guide"]
Because the two mistakes aren't equally bad. If the gain is too low, the drone is lazy. That's boring, but harmless. If it's too high, it begins to swing, quickly, and more and more. So you come from the harmless side.

[inner.5 | normal | labs, Module 7, "Stage 1"]
At each step, you give it a short order. Turn to the right with one hundred degrees per second, for a bit more than a tenth of a second. Then the same to the left. That's fifteen degrees in each direction. Before you do that, you check that the stand has enough room for it, and that your tilt limit doesn't cut it off.

[inner.6 | normal | labs, Module 7, "Stage 1" and "Data analysis"]
Then you look at the curve. How quickly does it get there? How far does it go beyond? And now you do what makes this lab special. You put the curve from your simulation on top of it, with the same gains, and the same order. Two lines in one picture.

[inner.7 | question | -]
You raise the gain once more, and suddenly the motors sound different. Rough, like a cat that doesn't want to be touched. What do you do?

[inner.8 | normal | PX4 Guide, "Multicopter PID Tuning Guide"]
You flip the switch, and you go back by one step. Your ears are a good instrument here. A fast swing that you cannot see yet, you can already hear. And feel the motors afterwards. If they're hot after a short run, they've worked against themselves the whole time.

[inner.9 | key | labs, Module 7, "Stage 1"]
Begin with half of your gains, and go up in small steps. Compare each step with the simulation. And when it sounds rough, go back.

## hold | Hold still

[hold.1 | normal | labs, Module 7, "Stage 1"]
The helmsman is good. Now you add the captain, the outer loop. From now on, you don't order a rate any more, but an angle. Lean ten degrees to the right, and stay there. Then twenty. Then back to zero.

[hold.2 | normal | labs, Module 7, "Stage 1"]
And then you disturb it. Take a wooden stick, and push gently against an arm of the drone. It should push back, and when you let go, it comes back to its place. You use a stick, and never your finger. It has to come from outside, far away from the propellers.

[hold.3 | normal | labs, Module 7, "Stage 1"]
There's one more test, and it's the nicest one. Turn off the motors, and clamp a small weight to one arm. A coin, or a screw. Now one side is heavier. Then you start again, and you order zero degrees.

[hold.4 | question | -]
What will the drone do, if your controller only looks at the present error?

[hold.5 | normal | m07.L2]
It'll hang a bit lower on the side of the coin. To hold the coin, it needs a torque. And it gets a torque only from an error. So a small error has to remain, for ever. You know the cure from the lecture. The integral part. It adds up the small error, until the error is gone.

[hold.6 | normal | labs, Module 7, "Stage 1" and "Acceptance criteria"]
And that's what you want to see in the log. It dips for a moment, then it slowly comes up, and at the end it stands at zero, with the coin. If it doesn't, your integral part doesn't work, or it hits its limit. In the air, there won't be a coin. But there'll be a battery that sits a little bit off the middle, and that's the same thing.

[hold.7 | key | labs, Module 7, "Stage 1"]
Order angles, disturb it with a stick, and hang a small weight on one side. A good controller gives you exactly zero, and with the weight, too.

## ball | On the ball

[ball.1 | normal | hardware guide, "Test stands before free flight"]
Now the second stand. A post, and on top of it, a small ball with a socket, five millimetres wide. The drone sits on it, and it can roll, pitch, and turn. All three at the same time. It just cannot fly away.

[ball.2 | normal | labs, Module 7, "Stage 2"]
You do the same steps again, for each axis. And you'll probably notice something. The drone that was so good on the hinge now behaves a bit differently. It leans, and it seems as if somebody was pulling at it, or pushing.

[ball.3 | question | -]
Think of a pencil that you try to balance on your fingertip. And then think of a lamp that hangs from the ceiling. What's the difference?

[ball.4 | normal | labs, Module 7, "Stage 2"]
The pencil has its weight above the point where it's held, so gravity tips it over. The lamp has its weight below, so gravity brings it back. Your ball isn't exactly in the centre of mass of the drone. So gravity plays along, a little bit. In free flight, it cannot do that.

[ball.5 | normal | -]
How much is it? Say that the ball is five millimetres below the centre of mass, and the drone leans by twenty degrees. Then gravity turns it with less than zero point zero zero one newton metres. That's tiny. But our drone is tiny, too. So you measure it, and you put it into your simulation. If you don't, you'll tune your controller for the stand, and not for the air.

[ball.6 | normal | labs, Module 7, "Stage 2"; m07.L5]
And now a test that was impossible on the hinge. You order a large tilt, and a turn, at the same moment. That's more than the motors can do. In the lecture, you've decided what to give up in this case. The yaw goes first. Now look at the log. Did it really happen like that? And did no motor get an order beyond its limit?

[ball.7 | normal | labs, Module 7, "Stage 2"]
If your stand can turn all the way around, there's one last test. Tell the drone to look almost exactly backwards. There are two ways to get there, and one of them is a bit shorter. It should take the short one, and it shouldn't change its mind on the way.

[ball.8 | key | labs, Module 7, "Stage 2"]
On the ball, all three axes are free. The stand itself adds a bit of gravity, so measure it. And test the moment when the motors cannot do everything.

## differ | When the two lines don't agree

[differ.1 | normal | labs, Module 7, "Data analysis"]
You now have many pictures with two lines. One from the drone, and one from the simulation. And they won't lie on top of each other. Everybody is a bit disappointed at this point. Don't be. This is the place where you learn the most.

[differ.2 | normal | labs, Module 7, "Data analysis"]
The lab gives you a clear rule. For each step, you compare how quickly it goes up, how far it goes beyond, and how long it takes to calm down. If the difference is larger than twenty percent, you have to explain it.

[differ.3 | question | -]
Let's try one. The real drone always gets there later than the simulated one. But at the end, both are at the same place. Whom do you suspect?

[differ.4 | normal | -]
Something that costs time. The motor might be slower than you thought. Or there's a delay in the loop, from the filter in the sensor, or from the calculation. Or the inertia is larger. Each of these leaves a slightly different trace, and you can test them one by one in the simulation.

[differ.5 | normal | labs, Module 7, "Data analysis" and "Safety rules"; PX4 Guide, "Multicopter PID Tuning Guide"]
And here's one that likes to hide. In the morning, everything was fine, and after three minutes, the drone is lazy. Look at the battery. When its voltage goes down, the same command gives you less thrust. That's why you write the voltage into the log as well. Without it, you'd search for a mistake that doesn't exist.

[differ.6 | normal | labs, Module 7, "Data analysis"]
When you've found the reason, you change the model, and not the gains. You put in the real inertia, the real motor, the real delay. Then you run the simulation again. And if the two lines now lie close together, you've got something precious. A simulation that you may believe, because it has met reality.

[differ.7 | plain | -]
There's a temptation here, and you should know it. It's easy to turn some number until the lines fit, without knowing why. But then the model is only painted to look right. With the next manoeuvre, the paint comes off.

[differ.8 | key | labs, Module 7, "Data analysis"]
A difference isn't a failure. Find the reason, put it into the model, and compare again. Then you've earned the right to trust your simulation.

## string | The first few seconds in the air

[string.1 | normal | hardware guide, "Test stands before free flight"; labs, Module 9, "Prerequisite"]
Between this lab and the next one, there's a small step that's easy to overlook. The first hover, on a string. The drone leaves the stand, and it holds itself level. You give the thrust with the stick, by hand. The next lab expects that you've done this.

[string.2 | normal | Shi et al. 2019, §I, p. 1]
There's something that no stand could show you. Close to the floor, the air has nowhere to go. It pushes back, it swirls, and the drone gets more lift than usual. Researchers write that this can help or disturb, and that it's hard to calculate, above all with several rotors.

[string.3 | normal | Grip et al. 2018, §III, pp. 5–6]
The Mars helicopter had a simple answer to that. It didn't stay there. It gave a strong push, to climb quickly over the first few centimetres. And during that time, it only watched its turning, and tried nothing clever. Do the same. Don't creep off the floor. Go up to half a metre, with a clear movement.

[string.4 | question | -]
Now it's hovering, perfectly level. And it slides slowly towards the wall. Is your controller bad?

[string.5 | normal | m10.L1]
No. Your controller holds the attitude, and nothing else. Nobody on board knows where the drone is. If it leans by only one degree, then after three seconds it has moved by almost eighty centimetres. You cannot see one degree. So for now, you're the one who holds the position, with your thumbs and with the string.

[string.6 | normal | hardware guide, "Test stands before free flight"]
Keep these flights short. Ten seconds are enough. Then you land, you turn it off, and you read the diary. If it was calm, and the angles stayed close to what you ordered, the stand has done its job.

[string.7 | key | -]
Leave the floor quickly, hover for ten seconds, and land. It will drift, and that's normal, because it doesn't know yet where it is.

## recap | What stays

[recap.1 | normal | -]
Let's look back. You've woken up the motors, with a multimeter, a limit, and no propellers. You've checked every number, and every sign. And you've looked at each propeller with your own eyes.

[recap.2 | normal | -]
On the hinge, you've measured the inertia and the motor. You've tuned the inner loop from the harmless side. Then came the outer loop, the stick, and the coin. And on the ball, all three axes together.

[recap.3 | normal | -]
And at the end, you've compared the two lines, and you've repaired the model. Remember the engineers with their helicopter. They did the same, and their machine flew on Mars.

[recap.4 | plain | labs, Module 7]
Now it's your turn. Plan three to five sessions, of two to three hours each. Don't do it late at night, and don't do it alone, if you can. At the end, write a short report, with a list of what's still open. That's your ticket for the first hover on the string.

[recap.5 | plain | -]
In the next video, the drone gets an eye for the height. It'll leave the ground, stand in the air, and come down on a path that it has calculated itself. Almost like a lander. See you there.
