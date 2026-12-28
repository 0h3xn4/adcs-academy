# h01.L8 The last metre

## open | Three feet per second

[open.1 | normal | Kraft et al. 1970, pp. 2–3]
Above the Moon, a lander comes down with two people inside. For a long time, the computer has followed a clever law, and has calculated its push again and again. And then, ten seconds before the end of the plan, it throws the clever law away.

[open.2 | normal | Kraft et al. 1970, pp. 2–3]
From now on, there's only one simple order. Go straight down, with three feet per second. That's not quite one metre, so about the speed of a slow walk. No curve, no plan any more. Just down, until the feet touch the ground.

[open.3 | question | -]
You know the clever law from Module nine. You've written it yourself. Why does it need a stupid helper, exactly at the moment that matters most?

[open.4 | normal | labs, Module 9, "Goal" | pause]
Today, you'll feel the answer in your own hands. This is the sixth drone lab, and it belongs to Module nine. Your drone will stand in the air, at a height that you've chosen. Then your own guidance law will bring it down, and a simple helper will put it on the floor.

[open.5 | normal | labs, Module 9, "Goal" | pause]
Only the height is guided today. Your controller from the last lab keeps the drone level. And the string makes sure that it doesn't slide away too far. So we take one single direction, up and down, and we do that one properly.

[open.6 | key | labs, Module 9, "Stages"]
By the end, you'll know how the drone measures its height, and why it needs two sensors for that. You'll know how to hold a height, and how to fly down on a calculated path. And you'll know how to land when the eye goes blind.

## eye | An eye that looks down

[eye.1 | normal | labs, Module 9, "Stage 1"; Matek 3901-L0X product page]
On the belly of your drone, there's now a small board. It weighs two grams, and it has two eyes. One of them is a camera for movement, and we leave that one for the next video. The other one measures distance. It looks straight down.

[eye.2 | normal | ST VL53L0X datasheet, DS11555, p. 1]
How does it do that? It sends out a flash of infrared light, which you cannot see. The light hits the floor, and it comes back. And the chip measures how long that took. It's called time of flight. The same idea as with an echo in the mountains, only with light.

[eye.3 | question | -]
From a height of one metre, the light has to go down and up again, so two metres. Light flies three hundred thousand kilometres in one second. How much time does the chip have to measure that?

[eye.4 | normal | -]
Less than seven nanoseconds. That's seven, divided by a billion. And if you want to know the height to one centimetre, you'd have to see a difference that's another hundred times smaller. That's why one flash isn't enough. The chip sends very many of them, and collects what comes back.

[eye.5 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
And that has a consequence. The more light comes back, the better it works. On a white surface, indoors, the maker promises at least one metre and twenty. On a dark grey one, it's only seventy centimetres. The same sensor, only with a different floor.

[eye.6 | question | labs, Module 9, "Stage 3" and "Stage 4"]
Now think of your lab. You want to hover at eighty centimetres, and later start your landing at one metre twenty. And you've put a soft, dark blanket on the floor. What will happen?

[eye.7 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
You've heard it in the second video. The drone climbs, and suddenly its eye doesn't see the floor any more. Not because something's broken. The blanket swallows the light. So you take something soft, but bright. A white sheet over the blanket, for example. And you test it before the flight, by hand, at the full height.

[eye.8 | normal | Matek 3901-L0X product page; labs, Module 9, "Stage 1"]
There's a limit at the other end, too. Below about eight centimetres, the sensor gives you nothing that you may trust. Please remember this number. It sounds harmless. But it means that your drone will be blind in the last moment before the ground.

[eye.9 | normal | labs, Module 9, "Stage 1"]
First, you only listen. The propellers are off. You put the drone at a fixed height, for one minute, and you write down what the eye says. The numbers will dance a bit. How much they dance, that's the first result of this lab. You'll need it three more times today.

[eye.10 | key | labs, Module 9, "Stage 1"; ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
The sensor measures how long light needs to the floor and back. It likes bright floors, and it's blind very close to the ground. So check your own floor, at your own height, before you fly.

## lean | When the drone leans

[lean.1 | normal | labs, Module 9, "Stage 1"]
The eye is fixed to the drone. So it doesn't look down. It looks where the belly points. As long as the drone is level, that's the same thing. But a drone is never quite level.

[lean.2 | question | -]
Take a torch in your hand, and shine it straight down at the floor. Now tilt your hand a bit. Does the beam get longer or shorter?

[lean.3 | normal | -]
Longer. It now goes down at an angle, and the way to the floor is longer. So your drone thinks, oh, I'm higher than I should be. And it goes down. But it hasn't climbed at all. It has only leaned.

[lean.4 | normal | -]
How bad is it? With ten degrees at a height of one metre, it's one and a half centimetres. You could live with that. But with twenty degrees, it's six centimetres already. And your lab allows you five on average.

[lean.5 | normal | labs, Module 9, "Stage 1"; M&C §2.9.6, p. 55]
Luckily, you know how far it leans. Your own attitude filter tells you. So you take the measured distance, and multiply it by the cosine of the roll, and by the cosine of the pitch. This product isn't new, by the way. It's one single element of the attitude matrix from Module two.

[lean.6 | question | labs, Module 9, "Stage 1"]
And how do you check that you haven't made a mistake? You need a test where you know the answer before you start.

[lean.7 | normal | labs, Module 9, "Stage 1"]
You hold the drone over the floor, and you tilt it by twenty degrees, without changing its height. The raw distance goes up. The corrected height should stay where it was. If it moves in the wrong direction, or twice as far, then something is wrong with your angle. You'll see that at once.

[lean.8 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
And here's something that the simple rule doesn't tell you. The light of this sensor isn't a thin beam, like a laser pointer. It's a cone, about twenty five degrees wide. So even when the drone leans, one edge of the cone still looks almost straight down.

[lean.9 | question | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
So what do you expect now, from the raw distance? Will it grow as much as the cosine says, or less? Write down your guess, and then measure it, at ten degrees, and at twenty. If your corrected height goes down when you tilt, you've found the reason. And then you trust the measurement, and not the rule.

[lean.10 | key | labs, Module 9, "Stage 1"]
A sensor that's fixed to the body measures along the body. With the attitude, you turn the distance into a height. And you test it with a tilt, because the real sensor sees a cone, and not a line.

## blend | Two liars, one truth

[blend.1 | normal | -]
Now you have a height. But to land softly, you need something else as well. You need to know how fast you're going down. And no sensor on this drone measures that.

[blend.2 | question | -]
You could calculate it. Take the height now, and the height a moment ago. The difference, divided by the time, that's the speed. What's wrong with that?

[blend.3 | normal | ST VL53L0X datasheet, DS11555, §6.3.1, Table 13, p. 23]
The dancing. Say that each height is wrong by three centimetres, once up, once down. And you measure thirty times per second. Then you divide this small error by a very short time. And your speed is wrong by more than one metre per second. You wanted to land with less than a third of that.

[blend.4 | normal | -]
There's a second sensor that knows something about it. The accelerometer. It feels each push, without any delay. If you add up its pushes, you get a speed, and it's wonderfully smooth.

[blend.5 | normal | -]
But you know this friend from the fourth video. It has a small, constant error. Say, one percent of gravity. You add it up twice, and after ten seconds, your height is wrong by five metres. Your drone thinks that it's flying under the roof, and it's lying on the floor.

[blend.6 | question | -]
So one of them is right in the long run, but it's nervous. The other one is calm, but it drifts away. Does that remind you of something?

[blend.7 | normal | labs, Module 9, "Stage 1"; m06.L2]
Of the gyro, and the star tracker. It's the same story, for the third time in this course. The fast sensor carries the estimate forward, and the slow one corrects it, a little bit at a time. And the tool for that is your Kalman filter. This time, it's a really small one, with only two numbers. The height, and the speed.

[blend.8 | normal | labs, Module 9, "Stage 1"]
And you already have the most important setting. How much does the eye dance? You've measured that at the beginning, in one quiet minute. So you don't have to guess how much the filter should trust it.

[blend.9 | question | labs, Module 9, "Stage 1"]
Now the test. Take the drone in your hand, and move it up and down for one minute. Then look at the speed from the filter. What must it not do?

[blend.10 | normal | labs, Module 9, "Stage 1"]
It must not come too late. Compare it with the speed that you calculate from the height, that nervous line. Your smooth line should run through the middle of it. If it runs behind, your filter is asleep. And a drone that learns too late that it's falling, lands hard.

[blend.11 | key | labs, Module 9, "Stage 1"]
The eye knows the height, but it's nervous. The accelerometer is calm, but it drifts. A small Kalman filter makes one good height and one good speed out of both. And it must not be late.

## desk | A hundred landings at the desk

[desk.1 | normal | labs, Module 9, "Stage 2"]
Before the drone flies, it flies at your desk. You write a very small world. It only has up and down. Thrust pushes up, gravity pulls down, and the motor reacts a bit too slowly, as you've measured it on the hinge.

[desk.2 | normal | labs, Module 9, "Stage 2"]
And you don't make this world too friendly. The eye dances, just as much as the real one. And the thrust is wrong by up to five percent. Because the battery gets weaker, or because your model isn't quite right.

[desk.3 | question | -]
Five percent, that doesn't sound like much. Let's say that your drone wants to stand in the air, and it gets five percent too little. Nobody corrects it. What happens?

[desk.4 | normal | -]
It sinks. Slowly at first, then faster and faster. From one metre and twenty, it's on the floor after a bit more than two seconds. So thrust alone cannot hold a height. Not even a very good guess.

[desk.5 | normal | labs, Module 9, "Stage 2"]
Then you let the computer land. Not once, but a hundred times. Each time with a different error, thrown with the dice. And the rule is hard. All hundred of them have to touch down with less than thirty centimetres per second. Not ninety nine.

[desk.6 | question | -]
Suppose that ninety eight are good, and two are too fast. Would you say, bad luck, and go and fly?

[desk.7 | normal | -]
Those two are the most valuable ones that you have. You know their dice, so you can play them again, as often as you like. You look at what was special about them. At the desk, that costs you an evening. In the air, it costs you a propeller, and you wouldn't even know why.

[desk.8 | plain | labs, Module 9, "Stage 2"]
And here's one good habit. The code that flies at the desk should be the same code that flies in the drone. Not a similar one. The same file, if you can. Otherwise, you've only tested its cousin.

[desk.9 | key | labs, Module 9, "Stage 2"]
A small world with one direction is enough. Make it as unfriendly as the real one, and land a hundred times. When all hundred are soft, you may go outside. So, to the string.

## stay | Stand still in the air

[stay.1 | normal | labs, Module 9, "Safety rules"]
Now the propellers go on. The drone hangs on its string, over something soft and bright. Around it, there are three metres of free space in each direction, and nobody is inside. You've tested the kill switch. And before that, without propellers, you've tested three more things.

[stay.2 | normal | labs, Module 9, "Safety rules"]
The first one is the ceiling. If the drone climbs above one metre and fifty, it stops all its plans, and comes down gently. The second one is for the eye. If it's silent for a tenth of a second, the drone does the same. You've tested that by covering the sensor.

[stay.3 | question | labs, Module 9, "Safety rules"]
The third one is a limit for sinking, and you know it from the second video. The drone comes down too fast. Something in you calls, danger, turn it off! Is that a good idea?

[stay.4 | normal | labs, Module 9, "Safety rules"]
No. If it's falling too fast, it needs more thrust, and not less. Turning off is right when somebody is in danger, or when the drone has lost control. But a drone that just sinks too quickly doesn't get better without motors. From eighty centimetres, it would hit the floor with four metres per second.

[stay.5 | normal | labs, Module 9, "Stage 3"]
Now comes the loop itself. You already know what thrust it needs to float, roughly. That's your starting value. And on top of it, there's a controller, which looks at the height and at the speed. A bit too low, a bit more thrust. Already on the way up, a bit less.

[stay.6 | normal | labs, Module 9, "Stage 3"; PX4 Guide, "Multicopter PID Tuning Guide"]
And the integral part is important here. During the flight, the battery gets empty, and the same command gives less thrust. So the right starting value moves away under your feet. The integral part follows it, quietly.

[stay.7 | question | -]
Before you start, the drone sits on the floor, and the target is eighty centimetres above it. The motors are still slow. What does the integral part do during this time?

[stay.8 | normal | m07.L2]
It adds up. More and more. And when the drone finally takes off, it shoots up, because all of that has to come out again. You know this from the lecture. It's called windup. So you only let it add up when the drone is really in the air. Or you limit it.

[stay.9 | normal | labs, Module 9, "Stage 3"]
And then it stands. Eighty centimetres above the floor, for half a minute. On average, it should be less than five centimetres away from its height. And if you order one metre, it should be there in less than three seconds. It's a strange feeling, when you see that for the first time. Nobody is holding it.

[stay.10 | key | labs, Module 9, "Stage 3" and "Safety rules"]
Hover thrust as a start, and a controller on top of it. The integral part follows the empty battery, but it must not add up on the floor. And if it sinks too fast, it needs more thrust, and never less.

## path | Down on a calculated path

[path.1 | normal | labs, Module 9, "Stage 4"]
And now, your law from the lecture. The drone stands at one metre and twenty. The target is five centimetres above the floor, and there, it should still sink with ten centimetres per second. And you give it six seconds for that.

[path.2 | normal | -]
You remember how the law thinks. It asks, where would I end up if I did nothing from now on? How far away is that from the target? And how wrong would my speed be? Out of these two misses, it calculates the push. And it asks again, fifty times per second.

[path.3 | question | labs, Module 9, "Stage 4"]
Here's a trap that sounds very small. Your law gives you an acceleration. And your controller for hovering already has a thrust that balances gravity. Do you add the two?

[path.4 | normal | labs, Module 9, "Stage 4"]
It depends on what's inside. If your law already knows about gravity, then its answer is the whole push, with the gravity in it. If you add the gravity again, you give twice as much. Then your drone doesn't land, it takes off like a rocket. So ask yourself before each flight, who pays for gravity? Exactly one of them.

[path.5 | question | -]
How strong is this push, compared with hovering? Six seconds for a bit more than one metre. Take a guess.

[path.6 | normal | -]
You'd hardly notice it. At the beginning, the thrust is less than two percent below hovering. At the end, it's one percent above. The drone never sinks faster than twenty seven centimetres per second. That's a landing for a sleeping cat.

[path.7 | normal | -]
If you only give it two seconds, it has to work. Then the thrust begins at eighty three percent, and it sinks three times as fast. So the time is your knob. A short time is bold, and a long time is gentle.

[path.8 | question | -]
But now think of the five percent from before. The law wants to take away two percent, and your motors are wrong by five. What does that do to our gentle landing?

[path.9 | normal | -]
I've calculated it, with a drone that uses only the law. With five percent too little, it's on the floor after less than three seconds, not after six. And it hits it with more than half a metre per second. The law does calculate again and again. But as long as there's a lot of time left, it's patient, and it corrects only a little.

[path.10 | normal | labs, Module 9, "Stage 4"]
So the lab lets both of them work together. The law draws the path, and says how much push it should need. And your controller for the height stays switched on, and holds the drone on this path. One makes the plan. The other one takes care that it comes true.

[path.11 | normal | labs, Module 9, "Stage 4"]
And when half a second is left, you stop asking the law. You remember, there's the time to go in the fraction, and it's getting tiny. Now each dance of the eye would become a kick for the motors. So you hold the last answer, and you hand over to the simple helper. Slowly down, always with the same speed. Just like on the Moon.

[path.12 | key | labs, Module 9, "Stage 4"]
The law draws the path, and the controller holds the drone on it. Count gravity exactly once. And half a second before the end, a simple, slow descent takes over.

## touch | The blind centimetres

[touch.1 | normal | Matek 3901-L0X product page; labs, Module 9, "Stage 1"]
Now the drone is almost down. Eight centimetres, seven, six. And exactly now, its eye goes blind. That's the number that I asked you to remember.

[touch.2 | question | labs, Module 9, "Safety rules"]
And you've built in a safety rule. No measurement for a tenth of a second, that's a fault. What's your drone going to do, in the middle of a perfect landing?

[touch.3 | normal | labs, Module 9, "Stage 1" and "Safety rules"]
It'll report a fault. So your code has to know the difference. A blind eye at one metre is a problem. A blind eye just above the floor, during the landing, that's expected. You should plan this before the flight, and not find it out during the flight.

[touch.4 | normal | labs, Module 9, "Stage 4" and "Stage 5"]
And how does it know its height during these last centimetres? Your filter can go on for a moment with the accelerometer alone. That's good enough for a short time. And your slow descent doesn't even need to know the height. It only goes down, until something says, I'm here.

[touch.5 | question | -]
But what says, I'm here? How does a drone notice that it's standing on the floor? Think about what changes, and what it can feel.

[touch.6 | normal | labs, Module 9, "Stage 5"; PX4 Guide, "Land Detector"]
You give the order to sink, and it doesn't sink any more. The thrust is low, and the speed is zero. Or you see the small bump in the accelerometer. The software P X four does it in several steps. First, it says, there's ground contact. Then, maybe landed. And only then, landed. Each step has to hold for a moment.

[touch.7 | question | -]
Why so careful? What's the worst thing that could happen here?

[touch.8 | normal | PX4 Guide, "Land Detector"]
That it believes it has landed, and it's still in the air. Then it turns off the motors. The guide of P X four warns about exactly that. If the value for the hover thrust is wrong, the drone can believe in the middle of the air that it's on the ground.

[touch.9 | normal | -]
And the other way round is bad, too. If it notices the floor too late, it stands there with running propellers, it hops, and it tips over. So one mistake costs you a fall, and the other one a propeller. You have to look for a good place in between, with your own logs.

[touch.10 | normal | labs, Module 9, "Stage 5"]
And how soft is soft? Your limit is thirty centimetres per second. Do you want to know what that feels like? Lift your drone by half a centimetre, and let it fall. That's all. That's how gently it should land. Five times in a row, without a hop, and with the motors off within one second.

[touch.11 | key | labs, Module 9, "Stage 5"]
The last centimetres are blind, and that belongs to the plan. The floor is found by several signs, and each one has to hold for a moment. Too early means a fall, and too late means a hop.

## recap | What stays

[recap.1 | normal | -]
Let's go back up once more, and look at the whole way. There's an eye that looks down, and it likes bright floors. There's the attitude, which turns a distance into a height. And there's a small filter, which makes a calm speed out of two sensors.

[recap.2 | normal | -]
At the desk, you've landed a hundred times. Then the drone stood in the air, on its string. And then your law drew a path, and your controller held it there. Gravity was counted once, and not twice.

[recap.3 | normal | Kraft et al. 1970, pp. 2–3]
And now you know why the lander on the Moon let go of its clever law. Close to the ground, there's too little time left to be clever. You need something simple there, that cannot get nervous.

[recap.4 | plain | labs, Module 9]
Now it's your turn. The lab needs three to four sessions, of two to three hours each. Change only one thing per flight. And at the end, put the landing from your desk next to the one from the drone, and ask yourself what the model has missed.

[recap.5 | plain | -]
The next video is the last one of this series. Then the drone does everything by itself. It takes off, it hovers, and it lands, and you only keep your finger on the switch. I'm looking forward to it. See you there.
