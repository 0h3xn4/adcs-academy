# h01.L1 Meet the drone

## open | Half a bar of chocolate

[open.1 | normal | hardware guide, "Why a small whoop"]
Take a bar of chocolate, and break it in half. What you have in your hand now weighs about fifty grams. That's how much our drone weighs, with its battery, its four motors, its computer, and all its sensors.

[open.2 | normal | -]
And this small thing will do what a lander does. It'll feel how it turns. It'll work out where up is. It'll decide what to do about it, many hundreds of times per second. And at the end, it'll take off, stand still in the air, and land, without a pilot.

[open.3 | question | -]
Now here's the part that matters. Who tells it how to do all of that?

[open.4 | normal | hardware guide, "Principle: you write the flight code, not the motor code"]
You do. You don't buy a finished drone, and you don't load somebody else's flight software. You write the code that reads the sensors. You write the filter, and you write the controllers. When it flies, it flies because your numbers are right.

[open.5 | normal | hardware guide, "Status" | pause]
In the course, you learn all the theory on a computer. This series is the other half. There are nine videos. In this one, we look at the parts. In the next one, we talk about safety. And then there's one video for each of the seven drone labs.

[open.6 | normal | -]
You can watch this one early, before you've bought anything. In fact, that's the best moment for it. Some of the mistakes that you can make with this drone are made in the shop.

[open.7 | normal | - | pause]
You don't need any electronics for today. If you know what a battery is, and that a motor turns, that's enough. Every other word gets explained when we meet it.

[open.8 | key | -]
By the end, you'll know every part of the drone, and what would go wrong without it. You'll know which part talks to which. And you'll know what to check before you order, so that you don't buy the wrong box.

## small | Why such a small one?

[small.1 | question | -]
Let's start with a fair question. If you want to learn how spacecraft are controlled, why do you build a drone at all?

[small.2 | normal | hardware guide, "Why a small whoop"]
Think of a lander, on its way down to the Moon. It has a sensor that feels its motion. It has a filter that works out its attitude. It has controllers, one inside the other. And it has a law that brings it down to the ground. A drone has exactly the same chain. It's only much cheaper.

[small.3 | normal | hardware guide, "Why a small whoop"]
And a drone has one more thing that makes it a good teacher. It's unstable. If you do nothing, it doesn't stay in the air. It falls over. So a mistake in your code cannot hide. You see it at once.

[small.4 | normal | Grip et al. 2018, p. 4; JPL news, 19 April 2021]
This isn't only a school exercise, by the way. The helicopter that flew on Mars was a small machine with rotors, a small laser that measured its height, and a computer that did everything alone. You'll meet it again and again in this series, because its engineers had to solve the same problems as you.

[small.5 | normal | hardware guide, "Why a small whoop"]
There are large drones and small ones. The first plan for this course was a drone with propellers of five inches. That's the size that people use for racing. The kit would have cost more than a thousand euros. And its propellers can hurt you badly.

[small.6 | normal | hardware guide, "Why a small whoop"; BetaFPV, Meteor75 Pro product page]
So we take a much smaller kind. People call it a whoop. It's a tiny drone, and each propeller sits inside a ring of plastic. From motor to motor, across the middle, it's about eight centimetres. It fits on your hand.

[small.7 | normal | hardware guide, "Bill of materials"]
The ring has a job. When the drone hits a wall, the ring touches the wall, and not the propeller. When it hits a chair, or a leg, it's the same. So you can fly it in a room, and a crash is usually just a noise.

[small.8 | question | -]
That sounds perfect. So what's the price? There's always a price.

[small.9 | normal | hardware guide, "Why a small whoop"]
There are three. First, it cannot carry much. A few grams of sensors, and that's it. Second, one battery lasts only for three or four minutes. And third, everything sits very close together. That's bad for one sensor in particular, and we'll come to that.

[small.10 | key | hardware guide, "Why a small whoop"]
A small drone has the same chain as a lander. Sense, estimate, decide, and push. It's cheap, it's unstable, and it shows you every mistake.

## line | One long line

[line.1 | normal | -]
Before we look at single parts, let's look at the whole. Imagine that you walk across a dark room, with a full cup of tea in your hand. What happens in your body?

[line.2 | normal | -]
Your ears feel that you're tipping to the left. A nerve carries this to your brain. Your brain decides, a bit to the right. Another nerve carries this to your legs. The muscles pull. And then your ears feel what has changed, and it all starts again.

[line.3 | normal | -]
The drone is built in the same way. There are senses, there's a brain, there are nerves, and there are muscles. And there's blood, that brings energy to all of them. That's the battery.

[line.4 | normal | -]
So let's follow one single moment. A breath of air pushes the drone to the left. The motion sensor feels the turn. The chip reads the number. Your code calculates four new commands, one for each motor. The commands go through a wire. The motors change their speed. And the drone comes back.

[line.5 | normal | labs, Module 3, task 3]
All of that has to happen fast. Our motion sensor gives a new number one thousand times per second. So there's only one millisecond between two of them. While you blink once, more than a hundred of these loops have already gone by.

[line.6 | question | -]
Now a small test. Suppose that you cut just one piece out of this line. Let's say, one wire to one motor. What would the drone do?

[line.7 | normal | -]
It would tip over to that corner, and it would fall. Three good motors don't help. A line is only as good as its weakest piece. That's why we look at every part now, and not only at the clever ones.

[line.8 | plain | -]
Senses, brain, nerves, muscles, and blood. When you hold a part in your hand, ask which of these it is. Then you know what it's for.

## brain | One board, five jobs

[brain.1 | normal | hardware guide, "Bill of materials"]
The most important part is a square board, not much bigger than a stamp. It weighs about five grams. It's called the flight controller. And on this small board, five different things live together.

[brain.2 | normal | hardware guide, "Bill of materials"; ArduPilot docs, "GOKU F405 HD 1-2S 12A ELRS AIO V2"]
The first one is the brain. It's a small computer on one single chip. The chip has a long name, S T M thirty two F four oh five. Here, your code lives. It runs at up to one hundred and sixty eight million steps per second.

[brain.3 | normal | STM32F405 datasheet, DS8626, §2 and §3.1]
Compared to your phone, that's very little. But it has something that your phone doesn't have. It does nothing else. No messages, no updates, no other programs. When it's time for the next step, it's there. And it has a special unit that calculates with decimal numbers directly in the hardware. For a filter, that's worth a lot.

[brain.4 | normal | ICM-42688-P datasheet, DS-000347, highlights and §4.7]
The second one is the motion sensor. It's a black square, smaller than a lentil, and it's called the I M U. That stands for inertial measurement unit. There are two instruments in it. Three gyros feel how fast the drone turns. And three accelerometers feel the push of everything that holds the drone up.

[brain.5 | normal | hardware guide, "Bill of materials"]
The third one is a memory of eight megabytes. It's the diary of the drone. In flight, there's no cable, and you cannot look inside. So the drone writes everything down, and you read it afterwards. You'll do more learning from this diary than from watching the drone.

[brain.6 | normal | hardware guide, "Bill of materials"]
The fourth one is the radio receiver. It listens to the remote control in your hand. It's already on the board, so you don't have to buy one, and you don't have to solder one.

[brain.7 | normal | PX4 Guide, "Basic Concepts", ESCs & Motors]
And the fifth one is the part that feeds the motors. It's called the E S C, the electronic speed controller. The brain only whispers, motor two, a bit more. The E S C turns this whisper into real power.

[brain.8 | question | hardware guide, "Principle: you write the flight code, not the motor code"]
Do you have to program this one, too?

[brain.9 | normal | hardware guide, "Principle: you write the flight code, not the motor code"]
No. And that's a decision. To turn such a motor, somebody has to switch its coils on and off at exactly the right moments. That's a science of its own, but it isn't guidance, navigation, or control. So the E S C keeps the software that it came with. You never touch it.

[brain.10 | normal | Betaflight docs, "DShot"; ArduPilot docs, "DShot ESCs"]
The brain talks to it in a small digital language, called D shot. Each message has sixteen bits. Eleven of them say how strong. One is a small question. And the last four are a checksum, so the E S C can notice when a message was damaged on its way. A damaged message is better thrown away than believed.

[brain.11 | normal | Betaflight docs, "DShot"]
There's one detail in this language that you should know from the beginning. A zero doesn't mean, turn very slowly. It means, off. The motor is disarmed. That's the message that you'll send for the first many weeks.

[brain.12 | key | -]
One board carries the brain, the motion sensor, the diary, the receiver, and the power for the motors. Your code runs on the brain. The software in the E S C stays as it is.

## muscle | Four muscles and some blood

[muscle.1 | normal | GetFPV, "All About Multirotor Drone FPV Motors"]
Now the muscles. There are four motors, and each one has a number, one one oh two. The first half says how wide its core is. Eleven millimetres. The second half says how high it is. Two millimetres. So this motor is about as big as a small coin.

[muscle.2 | normal | GetFPV, "All About Multirotor Drone FPV Motors"]
Then there's a second number, and it's a dangerous one, because it looks harmless. It's called K V. It tells you how fast the motor turns for each volt, when there's no propeller on it.

[muscle.3 | normal | -]
Let's calculate that once. Say that a motor has a K V of fourteen thousand. Our battery gives a bit less than four volts. Let's take three point eight. Fourteen thousand, times three point eight, is a bit more than fifty three thousand turns per minute. That's almost nine hundred turns in every second.

[muscle.4 | question | -]
So here's a trap. In the shop, you find the same motor with fourteen thousand, and with more than twenty thousand. They look the same, and they cost the same. Does it matter?

[muscle.5 | normal | hardware guide, "Bill of materials"; BetaFPV, Meteor75 Pro product page]
It does. The slower one was listed for a drone with two battery cells, so with double the voltage. The company that makes our frame builds a finished drone of the same size, with one single cell like ours. And there, it uses a motor with about twenty one thousand. With a K V that's too low, the drone might be too weak to climb. So check this number before you pay.

[muscle.6 | normal | hardware guide, "Bill of materials"]
On each motor sits a propeller with three blades. It's forty five millimetres wide. You buy more than one set, because you'll break some. That's not a sign that you're doing something wrong. It's part of the plan.

[muscle.7 | normal | m07.L5; hardware guide, "Test stands before free flight"]
And the propellers aren't all the same. Two of them turn to the left, and two turn to the right. So there are two different shapes, one for each direction. If you put one on the wrong motor, it blows the air up instead of down. We'll come back to that, because no test without propellers can find this mistake.

[muscle.8 | normal | hardware guide, "Bill of materials"]
And now the blood. The battery is one lithium cell, with five hundred and eighty milliampere hours. You buy four of them, so that one can fly while the others rest.

[muscle.9 | normal | -]
Let's see what this number means. If the drone empties the battery in four minutes, then it draws almost nine amperes on average. Your phone charger gives two or three. So this tiny battery works very hard, and that's why it gets a whole chapter in the next video.

[muscle.10 | normal | hardware guide, "Why a small whoop"; BetaFPV, Meteor75 Pro product page]
The battery is also the heaviest single part. A finished drone of this kind weighs thirty grams without it, and about fifty with it. So where you put the battery decides where the centre of mass is. If it slides forward by a few millimetres, the front motors have to work harder all the time.

[muscle.11 | key | -]
A motor has a size and a K V, and the K V has to fit to the battery. Two propellers turn left, two turn right. And the battery is small, strong, and empty after a few minutes.

## senses | Three more senses

[senses.1 | normal | -]
The motion sensor on the board is quick, but it's a bit like walking with closed eyes. It feels every movement, and it doesn't know where it is. So the drone gets three more senses, and each one answers a different question.

[senses.2 | normal | M&C §5.1, p. 184; hardware guide, "Bill of materials"]
The first question is, where's north? Gravity tells the drone where down is. But gravity cannot tell you which way the nose points. You can turn on the spot as often as you like, and down stays down. So we add a magnetometer, an electronic compass. It costs less than a cup of coffee.

[senses.3 | normal | M&C §4.5, p. 136]
And here's the sensor that suffers from the small size. A magnetometer measures all magnetic fields, added together. The field of the Earth is the one that we want. But a wire with a current makes a field, too, and so does a motor.

[senses.4 | question | -]
On a satellite, engineers put this sensor at the end of a long arm, far away from everything. We have a few centimetres. So what can we do?

[senses.5 | normal | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136]
As much as we can. The field of a small magnet gets weaker very quickly with the distance. With the third power, so twice as far means eight times weaker. So every centimetre counts. You put the sensor on top, as far away from the battery cable as possible. And you calibrate it with the battery fitted, so that it knows its neighbours.

[senses.6 | normal | hardware guide, "Bill of materials"; ST VL53L0X datasheet, DS11555, p. 1]
The second question is, how high am I? For that, there's a tiny laser that looks down. It sends out light that you cannot see, and it measures how long the light needs to the floor and back. It's a weak laser, in the class that is safe for the eyes. It works from eight centimetres up to about two metres.

[senses.7 | normal | -]
How long does the light need, by the way? From one metre above the floor, down and up again, it's less than seven nanoseconds. In one nanosecond, light travels only thirty centimetres. And this chip can measure that. And it's smaller than a grain of rice.

[senses.8 | normal | PX4 Guide, "Optical Flow"]
The third question is, am I sliding away? For that, there's a small camera that also looks down. It doesn't know what it sees. It only notices how the pattern of the floor moves. If the pattern moves to the back, you're flying forward.

[senses.9 | question | -]
But think of a train window. The trees close to you race past, and the mountain far away hardly moves. So what does the camera need to know, before it can tell you a speed?

[senses.10 | normal | PX4 Guide, "Optical Flow"]
The height. The same movement in the picture means a slow flight near the floor, or a fast flight high above it. So the camera and the laser belong together, and that's why we buy them as one part. It weighs two grams.

[senses.11 | normal | Matek 3901-L0X product page]
This part has two small wishes, and you should know them now. It needs light, at least sixty lux. That isn't much, but a dark room isn't enough. And its lens needs at least two centimetres of distance to the floor when the drone starts. So don't mount it so that it lies on the carpet.

[senses.12 | key | -]
The compass knows where north is, but it hears every wire. The laser knows the height. And the small camera sees you slide, if the laser tells it how high you are.

## hand | The wire to your hand

[hand.1 | normal | hardware guide, "Bill of materials"]
There's one more part, and you hold it in your hand. The remote control. Our drone will fly on its own, so you might think that you could save this money. Please don't.

[hand.2 | normal | hardware guide, "Bill of materials"; labs, Module 7, "Safety rules"]
On this remote control, there's one switch with two positions. We call it the kill switch. When you flip it, all four motors stop. At once, whatever the code wants. The hardware guide calls this part non negotiable. No kill switch, no test.

[hand.3 | question | -]
Your own code could stop the motors as well. So why do we want a switch in a human hand?

[hand.4 | normal | -]
Because the code is what we're testing. If it has a mistake, you cannot ask the mistake to stop the motors. You need a way that doesn't depend on the clever part. That's true in every test centre in the world. There's always somebody with a hand on a red button.

[hand.5 | normal | ExpressLRS docs, "Binding" and "Firmware Options"]
The radio link between the two has a name, too. It's E L R S, for express long range system. The remote control and the receiver have to know each other. That's called binding. They only find each other when both have the same major version of the software, and the same region.

[hand.6 | normal | hardware guide, "Rules in Germany"; ExpressLRS docs, "Firmware Options"]
And the region matters for the law. In Europe, you buy the version that's marked with E U and L B T. That stands for listen before talk. The radio first listens if the channel is free, and only then it talks. And it stays below one hundred milliwatts. A version for another region might work just as well on your desk, but you aren't allowed to use it here.

[hand.7 | key | -]
The remote control isn't there to fly the drone. It's there to stop it. Buy the European version, and keep the kill switch under your finger.

## shop | Before you press buy

[shop.1 | normal | hardware guide, "Bill of materials"]
Now you know all the parts. Together with the tools and the test stands, the kit costs about three hundred and seventy five euros, plus the shipping. The buying guide in the course names a German shop for every single part, with a link and a price.

[shop.2 | normal | buying guide, "How reliable is this?"]
The prices in there were researched in December twenty twenty six, and they came from a search engine, not from the shop itself. So they can be wrong today. Open each link, and look at three things. The price, the stock, and the exact version.

[shop.3 | normal | -]
The version is where people lose money. So let's go through the five points that look small and aren't. I'd write them on a piece of paper, and tick them off.

[shop.4 | normal | buying guide, "Before you order", point 1]
Point one is the motion sensor. The same flight controller is sold with two different sensors. The labs are written for the one with the number four two six eight eight. The name of the product has to contain it. If it says M P U six thousand, it's the wrong one. And the shop may ask if you want it with a radio receiver, or without. Take it with the receiver. Without one, your kill switch has nobody to talk to.

[shop.5 | normal | buying guide, "Before you order", point 3; hardware guide, "Bill of materials"]
Point two is the K V of the motors. You know this trap already. And while you're there, look at the shaft. The motor has a shaft of one and a half millimetres, and the propeller needs a hole of the same size.

[shop.6 | normal | buying guide, "Before you order", point 2; Matek 3901-L0X product page]
Point three is the supply of the laser and the camera. This part wants about five volts, but our battery has less than four and a half. So the board has to make five volts out of it. Look at the picture with the pins, and find a place that says five volts, before you order.

[shop.7 | normal | buying guide, "Before you order", points 4 and 8]
Point four is the radio. E U and L B T, on both sides. And point five is the charger. Our cells are of a special kind, called L I H V. The H V stands for high voltage. When they're full, they have four point three five volts, and a normal cell has four point two. So the charger must know this kind.

[shop.8 | normal | hardware guide, "When each part is needed"; buying guide, "Before you order", point 6]
And one more thing, for when the parcel arrives. The small compass exists with two different chips on boards that look the same. The two chips speak different languages. Take a magnifying glass, and read what's printed on it, before you write a single line of code for it.

[shop.9 | question | hardware guide, "When each part is needed"]
Do you have to buy all of this at once?

[shop.10 | normal | hardware guide, "When each part is needed"; buying guide, "Before you order", point 9; Matek 3901-L0X product page]
No. There's nothing to buy before Module two, and even then, you can do it in steps. For the labs in Modules three, four and five, you only need the board and a U S B cable. The compass comes in Module six. The motors, the battery, the remote control and the stand come in Module seven. And the laser with the camera waits until Module nine. But keep an eye on that one. Its maker has stopped building it. So if you know that you want to go all the way, buy it early, while a shop still has it.

[shop.11 | plain | -]
So you can start with one small board on your desk, and that's enough for months of work. If you find out that this isn't for you, you haven't lost much.

[shop.12 | key | -]
Check the exact version of the sensor, the K V, the five volts, the radio, and the charger. And if you like, buy in steps. The first labs need only the board and a cable.

## path | From the desk to the air

[path.1 | normal | hardware guide, "Test stands before free flight"]
How does a pile of parts become something that flies? Not in one jump. There are five steps, and at each one, the drone gets a little bit more freedom.

[path.2 | normal | hardware guide, "Test stands before free flight"]
First it lies on your desk, without propellers, on a U S B cable. That's where you spend most of your time. Then it gets propellers, and it hangs on a hinge, like a door. It can only turn around one axis, and it cannot go anywhere.

[path.3 | normal | hardware guide, "Test stands before free flight"]
Third, it sits on a small ball, like the ball at the back of a car that pulls a trailer. Now it can turn around all three axes, but it still cannot fly away. Fourth, it flies, but on a string, over a blanket. And only then, when all of that has worked, it flies free.

[path.4 | normal | Grip et al. 2018, §VIII, p. 14]
The engineers of the Mars helicopter did the same. They first bolted it down on a sensor that measures forces. They put it on a joint that could only roll and pitch. They swung it on a long arm. Every test let one thing free, and held all the others.

[path.5 | question | -]
Why so slowly? Why not just carefully try to fly?

[path.6 | normal | -]
Because in the air, everything happens at the same time. If it crashes after one second, was it the sensor, the filter, the controller, or a propeller on the wrong motor? You cannot know. On the hinge, there's only one thing that can be wrong. And it's still there when you've finished looking.

[path.7 | key | hardware guide, "Test stands before free flight"]
Desk, hinge, ball, string, free. At each step, only one new thing can go wrong. So you always know where to look.

## recap | What stays

[recap.1 | normal | -]
Let's go back to the piece of chocolate in your hand. It has a brain, on a board like a stamp. It has a motion sensor that feels every turn. It has a diary, four muscles, and a battery that works hard for a few minutes.

[recap.2 | normal | -]
It has a compass, a laser, and a small camera, for the three things that the motion sensor cannot know. And it has a wire to your hand that isn't a wire, and that always has the last word.

[recap.3 | normal | -]
The shop is the first place where you can make a mistake, and the cheapest place to avoid it. The version of the sensor, the K V, the five volts, the radio, and the charger.

[recap.4 | plain | -]
What can you do now? Open the hardware guide in the course, and read the table with the parts once more. For each line, say in your own words what would go wrong without it. If you can do that for all of them, you've understood this drone.

[recap.5 | plain | -]
In the next video, we stay on the ground. A man with a lot of experience wanted to land his drone, just like a hundred times before. It took one moment, and it cost him a large part of the sight in one eye. We'll talk about how you make sure that this never happens to you.
