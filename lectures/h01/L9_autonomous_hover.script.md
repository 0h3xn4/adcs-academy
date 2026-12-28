# h01.L9 All by itself

## open | Three hours of waiting

[open.1 | normal | JPL news, 19 April 2021]
It's the nineteenth of April, two thousand twenty one. On Mars, a small helicopter turns its rotors faster and faster, and it takes off. It climbs to three metres, it hovers for thirty seconds, and it lands. Thirty nine seconds, and everything is over.

[open.2 | normal | JPL news, 19 April 2021]
And nobody sees it. On Earth, people are sitting in front of their screens, and they know nothing. Only after more than three hours, the data arrives. There's a line that goes up, stays up, and comes down again. And then they cheer.

[open.3 | question | JPL news, 19 April 2021]
Nobody could have helped. No joystick reaches as far as Mars. So whatever could go wrong had to be solved before the flight, by the machine itself. How do you get so far that you dare to let go?

[open.4 | normal | labs, Module 10, "Stage 4" | pause]
Today, you do the same, at home, on a string. Your drone will take off, hover for thirty seconds, and land. All by itself, with your filter, and your controller, and your code. The same thirty seconds as on Mars. Only eighty centimetres high, and not three metres. And you may watch.

[open.5 | normal | labs, Module 10, "Prerequisite" | pause]
This is the last drone lab, and it belongs to Module ten. Everything that you've built comes together here. That also means that every old mistake comes back, if you've left one behind. So we don't rush. We let go of one thing at a time.

[open.6 | key | labs, Module 10, "Stages"]
By the end, you'll know how your code moves onto the chip, and how you make the chip believe that it's flying. You'll know the rules for a drone that decides for itself. And you'll know how to show that your simulation has told the truth.

## chip | Moving in

[chip.1 | normal | labs, Module 10, "Stage 1"]
We begin without propellers. Your flight code has worked on your computer up to now. And your computer is a palace. Now it moves into the small chip of the drone. There, everything is smaller, and slower, and nobody cleans up after you.

[chip.2 | question | labs, Module 10, "Stage 1"]
The first question is simple. Is it fast enough? You can measure that with a clock on the chip. You let it run for one minute, and you get thousands of times. Which one do you write down? The average?

[chip.3 | normal | labs, Module 10, "Stage 1"]
The longest one. A drone doesn't fall down on average. It falls in the one moment when the calculation isn't finished in time. So the rule of the lab says, even the slowest round may only use half of the time that it has. The other half is your reserve, for everything that's still to come.

[chip.4 | normal | labs, Module 10, "Stage 1"]
The second question is, does it calculate the same? You take a recording from the last labs, real numbers from the real sensor. You send them through the cable to the chip. It calculates, and sends the answers back. And your computer calculates the same thing, next to it.

[chip.5 | question | -]
You compare the two, and they're not equal. At the seventh place, they're different. Is that a mistake?

[chip.6 | normal | STM32F405 datasheet, DS8626, §2]
Think of the chip. Its calculating unit works in single precision, the short numbers. Your computer uses the long ones. So a small difference is normal. But how small? You decide that before you look, and you write down why. If you decide afterwards, each difference will look fine to you.

[chip.7 | normal | labs, Module 10, "Stage 1"]
And then you send it nonsense. Values that no sensor should ever send. You did that in Module ten, on the computer. Now you do it once more, on the chip. It may refuse them, or keep the old value. But it must never pass them on to the motors.

[chip.8 | key | labs, Module 10, "Stage 1"]
The slowest round counts, and it may use only half of the time. The chip and the computer have to agree, within a limit that you've justified before. And nonsense stays outside.

## dream | The drone dreams

[dream.1 | normal | labs, Module 10, "Stage 2"; PX4 Guide, "Hardware in the Loop Simulation (HITL)"]
Now comes my favourite part. The drone lies on the table, without propellers. It's connected to your computer with a cable. And it believes that it's flying. This is called hardware in the loop. The real board, with the real flight code, in a world that doesn't exist.

[dream.2 | normal | labs, Module 10, "Stage 2"]
Your computer calculates this world. It says, now you're here, and you're leaning a bit to the left. So your gyro would say this, and your eye would say that. It sends these numbers. The drone thinks, and answers, then I want these four commands for my motors. And the computer moves the world a little bit further.

[dream.3 | question | -]
Why do you do that? You've already flown your simulation a hundred times on the computer. What's new here?

[dream.4 | normal | -]
The time, and the wires. On your computer, the world waited politely until the controller was ready. Now there are two machines, and a cable between them. A message needs time. And maybe one gets lost.

[dream.5 | question | -]
Let's calculate it. You pack all the sensor values into one message, forty bytes long. Your serial line sends about one hundred and fifteen thousand bits per second. That sounds like a lot. Is it?

[dream.6 | normal | -]
Each byte needs ten bits on the wire. So one message takes three and a half milliseconds. If your loop runs a thousand times per second, it's already over three rounds late. And the answer still has to come back. So you either need a faster line, or you do something clever.

[dream.7 | normal | labs, Module 10, "Stage 2"]
The clever way is this. The world waits. The computer sends one step, and it only goes on when the answer is there. Then your flight takes longer than a real one, but no step gets lost. It's like a game of chess by post. Slow, but correct.

[dream.8 | normal | labs, Module 10, "Stage 2"]
In each message, there's also a number that counts up, and a checksum. With the number, you see if one is missing. With the checksum, you see if one is broken. You know both of them from your diary in the third video. One lost message that you cannot explain is one too many.

[dream.9 | normal | labs, Module 10, "Stage 2"]
And you measure how long a message takes, there and back. You take this delay, and put it into your simulation on the computer. Then you fly the same flights in both worlds, with the same dice. If they agree, you know something new. Your code can live with the real timing.

[dream.10 | question | -]
When the drone is dreaming, you can do things to it that you'd never do in real life. What would you try first?

[dream.11 | normal | labs, Module 10, "Stage 2"]
You make it fall. You tilt the world by forty degrees, and look if it turns off the motors. You take away its eye, in the middle of the flight, and look if it comes down gently. Nobody gets hurt, and nothing breaks. In the dream, it may crash as often as you like.

[dream.12 | key | labs, Module 10, "Stage 2"]
The real board flies in a calculated world. That tests the timing, the cable, and all the bad days. But the air is still only a model.

## weigh | The kitchen scale

[weigh.1 | normal | labs, Module 10, "Stage 3"]
And that's why we now need a kitchen scale. Your model says, with this command, a motor pushes this hard. But who has told your model that? Up to now, it was a number from a page, or a guess. Now you weigh it.

[weigh.2 | normal | labs, Module 10, "Stage 3" and "Safety rules"]
The frame is clamped to a stand, so that it cannot fly away. Really clamped, with screws. Then the propellers go on, and you put on the glasses. Nobody stands beside the propellers, because that's where a broken piece would fly. And the scale shows you how hard the arm pulls or pushes.

[weigh.3 | question | -]
The propeller blows air down. What happens, if this wind hits the plate of your scale?

[weigh.4 | normal | -]
Then you weigh the wind, too. The propeller pulls up, and the air pushes down on the plate. A part of the force cancels, and you measure too little. So you build it in such a way that the air can go past the scale. It's a small thing, but it decides if your number is worth anything.

[weigh.5 | normal | labs, Module 10, "Stage 3"; m10.L1]
You go up in small steps, and at each step you write down the command and the weight. Then you draw a curve through the points. It won't be a straight line. You know from the lecture that the thrust grows with the square of the speed. Twice as fast is four times as much.

[weigh.6 | question | -]
You do the same measurement twice. Once with a full battery, and once with a tired one. Will you get the same curve?

[weigh.7 | normal | PX4 Guide, "Multicopter PID Tuning Guide"]
No. The thrust depends strongly on the voltage of the battery. Say that the voltage goes down by one seventh, and the motor gets slower by the same part. Then about a quarter of the thrust is gone. That's a different drone. So write down the voltage next to each point.

[weigh.8 | normal | labs, Module 10, "Stage 3"]
And now, the moment of truth. Your simulation says, for hovering, you need this command. Your curve says, no, that one. If they differ by less than ten percent, you're fine. If not, you repair the model, and you fly all your simulated flights again. Yes, all of them. The old ones belong to a drone that doesn't exist.

[weigh.9 | key | labs, Module 10, "Stage 3"]
Weigh the thrust, with the frame clamped, and the air going past the scale. Write down the voltage as well. And if the model was wrong, repair it, and fly the simulation again.

## place | How it knows where it is

[place.1 | normal | labs, Module 10, "Stage 4"]
In the last lab, the drone slid slowly to the side, and only the string stopped it. This time, it should stay in its place, to about fifteen centimetres. For that, it needs the second eye on its belly. The small camera.

[place.2 | normal | PX4 Guide, "Optical Flow"]
This camera looks at the floor, and it doesn't look for things. It only asks, how does the picture move? It's called optical flow. You've met it in the first video, with the train and its window.

[place.3 | question | -]
Do you remember what the camera needs, before it can turn this movement into a speed?

[place.4 | normal | PX4 Guide, "Optical Flow"]
The height. The camera only sees an angle. You multiply how fast it changes by the height, and only then do you have a speed. That's why the two eyes sit next to each other on one board. If the height is wrong by ten percent, your speed is wrong by ten percent, too.

[place.5 | question | -]
And there's a trick that fools the camera. The drone stays exactly in its place, but it leans slowly to the side. What does the camera see?

[place.6 | normal | -]
The floor moves through the picture. Just as if the drone was flying. At eighty centimetres, a speed of ten centimetres per second looks the same as a turn of seven degrees per second. The camera cannot tell the two apart.

[place.7 | normal | PX4 Guide, "Optical Flow"]
But you have a gyro. It knows how fast the drone is turning. So you subtract the turning, and what's left is the real movement. For that, both have to have the right sign, and the same moment in time. You can test it by hand. Turn the drone without moving it, and the speed should stay at zero.

[place.8 | normal | Matek 3901-L0X product page]
This eye has its wishes, too. It needs light, a normal bright room, and not a cosy evening. And it needs a floor with something on it. Think of our white sheet from the last video. The first eye loves it. But for the second one, it's like looking into fog.

[place.9 | question | -]
So one eye wants it white, and the other one wants to see a pattern. What do you put on the floor?

[place.10 | plain | -]
Something bright, with a clear pattern on it. For example, the white sheet, and on top of it, some dark tape, criss cross. Then test it by hand, before you fly. Both eyes have to be happy at the same time.

[place.11 | normal | -]
And one honest word. This eye measures a speed, and not a place. The place comes from adding up. If the speed is wrong by only one centimetre per second, you're thirty centimetres away after half a minute. And the drone won't notice. Its own diary will say, I was here the whole time.

[place.12 | key | labs, Module 10, "Stage 4"]
The flow of the picture, times the height, minus the turning. That gives you a speed. The place is only added up, so it drifts. If you want to know the truth, put a mark on the floor, and film it with your phone.

## rules | Who's allowed to switch off?

[rules.1 | normal | labs, Module 10, "Safety rules"]
Up to now, you decided everything. Now the drone decides. So it needs rules, and they have to be clear before it takes off for the first time. When may it start? When does it give up? And how?

[rules.2 | normal | labs, Module 10, "Safety rules"]
Starting is easy. It may only start when it stands on the floor, when it's level, and when its filter is healthy. If one of these is missing, it says no. That sounds strict. But a drone that doesn't know where up is must not turn on its motors.

[rules.3 | question | -]
Giving up is harder. Suppose that the range sensor fails, at a height of eighty centimetres. Or the radio is gone. Or the drone climbs too high. Should it turn off the motors?

[rules.4 | normal | labs, Module 10, "Safety rules"]
You could say, better safe than sorry. But motors off means that it falls. In all three cases, the drone still knows how to stay level. So it does something better. It holds itself level, takes a fixed thrust, a little too small for hovering, and sinks gently to the floor.

[rules.5 | question | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules"]
You've heard this in the second video, too. But do you remember the lab with the hinge? There, the motors had to stop when the radio was gone. And now, they mustn't. Is that a contradiction?

[rules.6 | normal | -]
No. On the hinge, the drone couldn't fall. So off was the safest thing. In the air, off is a crash. The safe answer isn't always the same. It depends on where you are. That's one of the most important sentences for everybody who builds something that flies.

[rules.7 | normal | labs, Module 10, "Safety rules"]
And when is it really off? Only in two cases. When you flip the kill switch. Or when it leans by more than thirty five degrees. In our gentle flights, it never leans like that. If it does, it's lost control, and then the motors can only do more damage.

[rules.8 | normal | labs, Module 10, "Safety rules"]
There's one more switch, and it's a quiet one. It takes the drone back into the old mode, where you give the thrust by hand, and it only holds itself level. This is your way out when something looks strange, but isn't dangerous yet. So your thumb has two switches. You should find both of them with your eyes closed.

[rules.9 | key | labs, Module 10, "Safety rules"]
It starts only on the floor, level, and healthy. Motors off only for the switch, or when it leans too far. For everything else, it sinks gently. And each rule has been tested in the dream, and on the table, before it flies.

## fly | Let go

[fly.1 | normal | labs, Module 10, "Safety rules" and "Stage 4"]
So. The string is fixed, the floor is soft and bright, and nobody is inside the circle. You've written down what you expect. You've got your thumb on the switch. And then you tell it, go.

[fly.2 | normal | Shi et al. 2019, §I, p. 1; Matek 3901-L0X product page]
The first few centimetres are the strangest ones. The air swirls below the drone. The range sensor doesn't say anything useful yet, because the floor is too close. And the camera sees almost nothing. Exactly when it takes off, it knows the least.

[fly.3 | question | -]
What would a controller for the position do, if you switched it on at this moment?

[fly.4 | normal | Grip et al. 2018, §III, pp. 5–6]
It would work with all its strength on numbers that aren't true. So you do it like the helicopter on Mars. During the first moment, it only watched its turning, and it climbed with a fixed push. Only a few centimetres higher, the rest came on. Do the same, and let it come on softly, not with a kick.

[fly.5 | normal | labs, Module 10, "Stage 4"]
Then it follows a soft curve up to eighty centimetres. You don't tell it, be up there now. You tell it, for each moment, where it should be. And then it stands. Ten seconds. Twenty. Thirty. For the first time, you're not doing anything at all.

[fly.6 | normal | labs, Module 10, "Stage 4"]
In the first flights, you still land it yourself, by hand. One new thing per flight, you know that. And when it has hovered five times in a row, within its limits, then you give away the landing, too. You've practised it in the last lab.

[fly.7 | question | -]
Why five times in a row? And why not five good ones out of ten?

[fly.8 | normal | labs, Module 10, "Stage 5"; m10.L4]
Five out of ten means that every second flight goes wrong. In a row means that you cannot pick the good ones. But stay honest. You know from the last lecture that five good flights aren't a proof. They only say that the drone isn't very bad. The hundreds of flights at your desk have to say the rest.

[fly.9 | normal | labs, Module 10, "Stage 5"]
And then the whole thing. Take off, hover, land, motors off. Five times, and you haven't touched anything. I'd like to say something wise here. But I think that you'll just stand there, and grin.

[fly.10 | key | labs, Module 10, "Stage 4" and "Stage 5"]
Get away from the floor quickly, and let the position control come on later. First only the hover, then the landing, too. Five times in a row, and your thumb stays on the switch.

## truth | Did your simulation tell the truth?

[truth.1 | normal | labs, Module 10, "Stage 6"]
You could stop here. It flies. But a hobby pilot can also make a drone hover. What makes you an engineer comes now, and it happens at the desk. You take your flight, and you fly it once more in the simulation.

[truth.2 | normal | labs, Module 10, "Stage 6"]
The same path, the same controller, the weight from the scale, and the measured thrust. And then you put the two on top of each other. It's the same idea as on the hinge. But this time, it's the whole drone.

[truth.3 | normal | labs, Module 10, "Stage 6"]
You make a small table. How much thrust did it need for hovering? How much did it tremble? How far did it shoot beyond the height, and how long did it take to calm down? For each line, you write down two numbers, the one from the simulation, and the one from the flight.

[truth.4 | question | -]
And now the third column. It's called, why? Suppose that the real drone trembles much more than the simulated one. What did your simulation not know?

[truth.5 | normal | labs, Module 10, "Stage 6"]
There's a list of suspects. Your model from Module ten has left some things out on purpose. The drag of the air. The motors, which need time. The spinning propellers, which are small gyroscopes. And the floor, which throws the air back. Each of them leaves its own trace.

[truth.6 | normal | labs, Module 10, "Stage 6"]
But a suspicion isn't an answer. For each line, you need a measurement that supports it. If you think that it's the floor, then fly a bit higher, and see if it gets better. If you think that it's the shaking of the motors, look into the diary, at which frequency it trembles.

[truth.7 | question | -]
What if you don't find a reason for one of the differences?

[truth.8 | plain | -]
Then you write exactly that. I don't know yet. And what you'd measure next. That's not a weakness in your report. The people who read such reports for a living look for this sentence. If it's missing, they get suspicious.

[truth.9 | key | labs, Module 10, "Stage 6"]
Fly the same flight again in the simulation, and compare them line by line. Each difference gets a reason, and each reason gets a measurement. And what you don't know, you write down.

## recap | What stays

[recap.1 | normal | -]
Let's look back once more. Your code moved into the chip, and it was fast enough, even in its slowest moment. Then the drone dreamed that it was flying, and in this dream, it was allowed to crash. And a kitchen scale told your model the truth.

[recap.2 | normal | -]
You've given it a second eye, and rules for bad days. Then you let go, step by step. And at the end, you compared the flight with what you'd expected.

[recap.3 | plain | labs, Module 10]
Now it's your turn. The lab needs four to six sessions, of two to three hours each. The report has four pages at most, and in your table, there's a reason behind each difference. Take your time. There's no prize for being fast.

[recap.4 | normal | -]
And with that, this series is over. Think of the first video. There was half a bar of chocolate in your hand, and that was the weight of the drone. You've been careful with a battery. You've listened to a sensor for three hours, and you've unmasked a forger. You've put a drone on a hinge, and on a ball, and on a string.

[recap.5 | normal | -]
None of these steps was spectacular. And that's the secret. The people who flew a helicopter on Mars had done all the small, boring steps before. So when the moment came, they could let go, and wait for three hours.

[recap.6 | normal | -]
I wish you a soft landing. And please, take off the propellers before you put the drone away. Goodbye, and thank you for watching.
