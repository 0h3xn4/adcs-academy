# h01.L6 Your filter on the chip

## open | The same letter, twice

[open.1 | normal | -]
You have a letter in German, and it's important. So you give it to somebody who translates it into Japanese. Now you hold the translation in your hand, and you cannot read a word of it. How do you find out if it's right?

[open.2 | question | -]
You could ask the translator. But what will the translator say?

[open.3 | normal | -]
Of course it's right. So you do something smarter. You take ten sentences, and you ask questions about them, in both languages. Who's coming? When? With how many people? If the answers are the same in German and in Japanese, sentence after sentence, then the translation is good. You never had to learn Japanese for that.

[open.4 | normal | labs, Module 6, "Goal" | pause]
That's the fourth drone lab. It belongs to Module six. You've written your attitude filter in Python, and it works. Now it has to run on the small chip, and the chip speaks C. So you translate it. And then you prove that nothing has got lost.

[open.5 | normal | labs, Module 6, "Safety and setup" | pause]
The drone stays on the desk, and the propellers stay in the box, for the whole lab. But for the first time, it'll know something. You take it in your hand, you turn it, and on the screen, a picture of it turns in the same way. That's a moment that you won't forget.

[open.6 | key | labs, Module 6, "Acceptance criteria"]
By the end, you'll know how to move a filter onto a small computer, step by step. You'll know how three twins can check each other. You'll know what your chip can manage in one millisecond. And you'll know why the compass is the difficult one.

## compass | The witness with a bad reputation

[compass.1 | normal | -]
Let's begin with the new part. In the first video, we talked about the compass, the small magnetometer. Now you connect it. And this sensor needs more attention than all the others.

[compass.2 | normal | M&C §5.1, p. 184]
First, why do you need it at all? The gyro carries the attitude from one moment to the next. The accelerometer says where down is. With down, you can correct two angles, roll and pitch. But if you turn on the spot, down stays down. For the third angle, you need a second direction. And that's north.

[compass.3 | question | -]
Now let's see what this poor sensor has to live with. There's a wire to the battery, two centimetres away from it. Say that five amperes flow through it. How strong is the field of this wire, compared to the field of the Earth?

[compass.4 | normal | M&C §11.1, p. 405]
We can calculate that. The wire makes about fifty microtesla. And the Earth, if we treat it as a simple magnet, makes between thirty and sixty, depending on where you live. So one single wire is as strong as the whole planet.

[compass.5 | normal | -]
In reality, it's a bit kinder. The current also has to flow back, through a second wire. And if the two wires lie close together, their fields nearly cancel each other. So twist them, or tape them together. That costs nothing, and it may help more than a better sensor.

[compass.6 | normal | labs, Module 6, "Magnetometer"; M&C §4.5, p. 136]
And then, distance. You put the compass on the top of the drone, as far away from the battery wire and the motors as you can. Then you calibrate it there. Not on the desk next to the drone, but in its final place, and with the battery fitted. Because the battery and the screws are part of what it feels.

[compass.7 | normal | m06.L2; De Silva & Mann 2016, §2.1, p. 3]
You know from the lecture about sensors how that works. You turn the drone in all directions, and the points should lie around zero. If they're all shifted to one side, that's the iron on board, and you subtract it. And you should know that inside a house, with steel in the walls, north isn't always north.

[compass.8 | question | labs, Module 6, "Magnetometer"]
What if you don't want to do all of that? Is there a way without a compass?

[compass.9 | normal | labs, Module 6, "Magnetometer"]
There is, and the lab allows it. You leave it out. Then roll and pitch are still good, but nobody corrects the heading any more. It slowly runs away, with the gyro. And a good filter knows that. Its uncertainty about the heading grows and grows. You should be able to see exactly that in your log.

[compass.10 | normal | buying guide, "Before you order", point 6]
And if you do connect it, begin as you did with the motion sensor. Ask for its name. Remember that there are two different chips on boards that look the same. If you talk to one of them in the language of the other, you don't get an error. You get numbers, and they're nonsense. That's worse.

[compass.11 | key | labs, Module 6, "Magnetometer"]
Mount the compass far away from the power wires, and calibrate it in its final place. Or leave it out, and accept that nobody watches the heading. Write down which way you took.

## desk | Think before you type

[desk.1 | normal | labs, Module 6, "Stage 1"]
Now the translation. And the lab starts in a place that surprises many people. Not at the keyboard, but on a sheet of paper. There are three questions that you should answer before you write one line.

[desk.2 | normal | labs, Module 6, "Stage 1"]
The first one is, with how many digits do you calculate? Python takes about sixteen, and it never asks you. On a small chip, there's also a smaller size, with only about seven.

[desk.3 | normal | STM32F405 datasheet, DS8626, §2]
And here, the chip has an opinion. The part of our chip that's made for such calculations handles the small size directly, in the hardware. The large size isn't built in. It has to be put together from many small steps, and that takes much longer.

[desk.4 | question | -]
Are seven digits enough for a filter that carries the attitude of a drone?

[desk.5 | normal | -]
Let's try it. We take a drone that swings and turns for two minutes. We add up the turns one thousand times per second, once with sixteen digits, and once with seven. After one hundred and twenty thousand steps, the two attitudes differ by about zero point zero one degrees. That's fine for us.

[desk.6 | normal | labs, Module 6, "Stage 1"]
But that was only one part of the filter. There are places where seven digits can hurt you. When you subtract two numbers that are almost the same. When something tiny is added to something large. And when a matrix has to stay symmetric, step after step. The lab asks you to find these places in your own filter, and to write them down.

[desk.7 | normal | labs, Module 6, "Stage 1"]
The second question is, how large is everything? On the chip, you don't ask for memory while the filter runs. You say at the beginning, this matrix has six rows and six columns, and it stays like that for ever. Then nothing can run out in the middle of the flight.

[desk.8 | normal | labs, Module 6, "Stage 1"]
And the third question is, who works when? Carrying the attitude with the gyro has to happen with every sample. But gravity and north don't change so quickly. So the accelerometer and the compass may come less often, perhaps fifty or a hundred times per second.

[desk.9 | key | labs, Module 6, "Stage 1"]
How many digits, how large, and how often. You answer these three on paper. Then the typing is the easy part.

## port | One room at a time

[port.1 | normal | -]
Then you translate. And there's a mistake that nearly everybody makes the first time. They translate the whole filter in one weekend, they load it onto the chip, and it doesn't work. And now?

[port.2 | normal | -]
Now the mistake can be anywhere. In the mathematics, in the language, in the sensor, in the cable, in the clock. It's like a house where the light is out, and you don't know if it's the bulb, the switch, or the power station.

[port.3 | normal | labs, Module 6, "Stage 2"]
So the lab goes another way. Your C code doesn't go onto the chip first. It stays on your computer. You write it in files of its own, that know nothing about sensors, or cables, or chips. Only numbers in, and numbers out. Then the same files can run in both worlds.

[port.4 | question | -]
What do you gain, if the code runs on the wrong computer?

[port.5 | normal | labs, Module 6, "Stage 2"]
You've changed only one thing, the language. All the rest is still your comfortable desk. If something is different now, it's the translation. And you can test it as you've learned it. You call the C function from Python, you give the same numbers to both, and you compare what comes out.

[port.6 | normal | labs, Module 6, "Stage 2"]
And you do it in small pieces. First only one step of the gyro. Then only one correction. With random inputs, a few thousand of them. When a small piece is right, you put it on the shelf, and you don't touch it any more. Then the next one.

[port.7 | normal | -]
By the way, take random numbers that are ugly, too. Large angles, a zero point that's much too big, a drone that's upside down. If you test only with the drone standing level, then half of your matrix is zero. And a wrong sign in front of a zero is invisible.

[port.8 | key | labs, Module 6, "Stage 2"]
Change only one thing at a time. First the language, on your own computer, in small pieces, with ugly random inputs. The chip comes later.

## three | Three twins

[three.1 | normal | labs, Module 6, "Stage 3"]
Now comes the heart of this lab. You take the drone in your hand, with the cable, and you record a file. Two to five minutes. You turn it slowly, you turn it fast, around all three axes. The board writes down the raw numbers of the sensors, with their times.

[three.2 | normal | labs, Module 6, "Stage 3"]
And then this one file goes through three filters. The first one is your old filter, in Python. The second one is the C code on your computer. And the third one is the same C code, but on the chip. You send the file through the cable to the board, and the board pretends that all of this is happening right now.

[three.3 | normal | labs, Module 6, "Stage 3"]
All three get the same input. All three start with the same values. So all three have to say the same thing, for each sample. And if they don't, look at how nicely this is built.

[three.4 | question | -]
Suppose that the first two agree, but the third one is different. Where's the mistake?

[three.5 | normal | -]
Not in the translation, because the second one has the same code as the third one. So it's something on the chip. Maybe the compiler, maybe a number that got damaged in the cable, maybe a piece of memory that somebody else has used. You've cut the house in half, with a single question.

[three.6 | question | -]
And if it's the other way round? The second and the third one agree, but the first one doesn't.

[three.7 | normal | -]
Then the chip is innocent. The two languages say something different, so it's the translation, or the number of digits. And you can look for it on your own computer, with all your tools, without a cable. That's why there are three, and not two.

[three.8 | normal | labs, Module 6, "Acceptance criteria"]
How close do they have to be? Between Python and C, the lab allows five times ten to the minus four radians. That's about zero point zero three degrees. That's the price for seven digits instead of sixteen. Between the two C versions, it's five times stricter, because there, only the compiler and the hardware are different.

[three.9 | normal | -]
In our small test from before, with two minutes of turning, the seven digits cost less than half of what the lab allows. So the limit is fair. If you're far above it, that isn't rounding. Then you have a mistake, and you should look for it, even if the picture on the screen looks good.

[three.10 | key | labs, Module 6, "Stage 3"]
One file, three filters. Python, C on your computer, and C on the chip. Whoever disagrees tells you where to look.

## live | The first time it's alive

[live.1 | normal | labs, Module 6, "Stage 4"]
Up to now, the chip has only listened to old stories. Now it gets the real sensors. A new sample comes, the bell rings, and the filter takes one step. And in the next millisecond, again.

[live.2 | normal | labs, Module 6, "Stage 4"]
The board sends its answer to your computer. The attitude, the zero point, and how sure it is. But not a thousand times per second. Fifty times is enough for your eyes, and it leaves the cable free. The raw sensor data goes into the log as well, at the full speed.

[live.3 | question | -]
Why should you still save the raw data? The filter works now.

[live.4 | normal | labs, Module 6, "Stage 4"]
Because one day, it'll do something strange. And then you want to play the same moment again. You take the raw data from exactly this minute, and you send it through your filter in Python. You can stop it, look inside, and go back. A strange moment that you cannot repeat is only a story. A strange moment in a file is a piece of work.

[live.5 | normal | m06.L4]
And then play with it. Lay the drone on the table, and watch the uncertainty shrink. Move it quickly to the side, without turning it. The accelerometer now lies, because it feels your hand. If your filter has the small guard from the lecture, the horizon stays where it is.

[live.6 | normal | labs, Module 6, "Acceptance criteria"]
But a good feeling isn't a proof. So you test it as you've learned it, with the surprises. For each measurement, there's a difference between what the filter expected and what came. You replay the flight in Python, and you check if these surprises are as large as the filter says. And if they aren't, you write down where, and why.

[live.7 | normal | labs, Module 6, "Acceptance criteria"]
And you watch two small signs of health on the board itself. The length of the quaternion has to stay at one. And the smallest eigenvalue of the uncertainty matrix has to stay above zero. If one of them begins to creep away, the filter will soon tell you nonsense. It's like the temperature of a patient.

[live.8 | key | labs, Module 6, "Stage 4"]
Send a little to the screen, but save everything that's raw. Then you can play every strange moment again. And watch the length of the quaternion, and the health of the matrix.

## budget | One millisecond is a budget

[budget.1 | normal | -]
There's one question left, and in Python, you never had to ask it. Is it fast enough?

[budget.2 | normal | STM32F405 datasheet, DS8626, §2]
Our chip makes one hundred and sixty eight million steps per second. The gyro gives one thousand samples per second. So for each sample, there are one hundred and sixty eight thousand steps. That sounds like a lot. But a matrix with six rows and six columns eats many of them.

[budget.3 | normal | labs, Module 6, "Acceptance criteria"]
And the lab doesn't give you all of them. The filter may use only thirty percent of the time. That's about fifty thousand steps.

[budget.4 | question | -]
Only thirty? What do you do with the other seventy?

[budget.5 | normal | -]
You'll need them. The controllers will come in Module seven, and they want their share. The radio wants to be heard, the diary wants to be written, and the laser sends its height. And some of the time has to stay free. Somebody who plans one hundred percent of the day is late every evening.

[budget.6 | normal | labs, Module 6, "Stage 5"]
So you measure. The chip has a small counter that counts its own steps. You read it before the filter, and after it. And you do that at least ten thousand times.

[budget.7 | question | -]
Why so many times? One measurement would tell you how long it takes.

[budget.8 | normal | labs, Module 6, "Stage 5"]
Because it doesn't always take the same time. Sometimes there's only the gyro step. Sometimes the gyro, the accelerometer, and the compass all come together. And sometimes a bell rings right in the middle. The average is nice to know. But the drone doesn't fall down because of the average. It falls because of the worst case.

[budget.9 | normal | labs, Module 6, "Acceptance criteria"]
And then the long test. Let the filter run for ten minutes, and count if it has missed a sample. Ten minutes are six hundred thousand steps. The number that you want to see is zero.

[budget.10 | question | -]
What if your filter is too slow? Do you need a faster chip?

[budget.11 | normal | labs, Module 6, "Stage 1" and "Stage 5"]
Usually not. First you look at your table, and you find the step that eats the most. Often, half of the numbers in a matrix are zero, and you calculate with them anyway. Or something works with sixteen digits, because you've forgotten one small letter in the code. And if that isn't enough, the corrections can come less often. But you measure first. If you guess, you'll make the wrong part faster.

[budget.12 | key | labs, Module 6, "Acceptance criteria"]
Every sample has a budget of one millisecond, and the filter gets thirty percent of it. Measure the worst case, and not only the average.

## trust | When is it good enough?

[trust.1 | normal | -]
Let's stop for a moment, and look at what you have now. The twins agree. The chip is fast enough. Is the filter right?

[trust.2 | question | -]
Think about the letter from the beginning. If the German letter has a mistake, what's in the Japanese one?

[trust.3 | normal | -]
The same mistake, in perfect Japanese. The twin test only says that both do the same thing. It doesn't say that the thing is good. You've tested the filter itself before, in the project, with a hundred simulated flights. The two tests answer two different questions, and you need both.

[trust.4 | normal | -]
And now there's a third one, that you can only do with the real thing. Put the drone on a table, and turn it by ninety degrees against the edge of a book. What does the filter say? Turn it back. Does it come back to zero? It's simple, and it finds mistakes that no simulation knows. A sensor that's mounted the wrong way round, for example.

[trust.5 | normal | labs, Module 6, "Review"]
Why do we take this so seriously? Because of what comes next. In the next lab, the drone gets its propellers. And then this filter decides how hard the motors push. If it's wrong by ten degrees, the drone will do its best to stand at an angle of ten degrees. With full conviction.

[trust.6 | key | labs, Module 6, "Review"]
The twins prove that the translation is right. The simulation proves that the filter is good. And the book on the table proves that it fits to this drone. Before a propeller goes on, you want all three.

## recap | What stays

[recap.1 | normal | -]
You've moved a filter from one world into another. And the trick was never to change two things at once. First the language, then the chip, then the real sensors. At each step, there was a twin that you could ask.

[recap.2 | normal | -]
You've seen that a wire can be as strong as the Earth. That seven digits are enough, if you know where they aren't. And that a chip has a budget, just like you.

[recap.3 | normal | -]
And you save the raw data, always. It's your time machine.

[recap.4 | plain | labs, Module 6]
Now it's your turn. This lab is larger than the ones before. Plan eight to twelve hours, over one or two weeks. Start with the sheet of paper. And enjoy the moment when the picture on the screen turns for the first time.

[recap.5 | plain | -]
In the next video, it gets loud. The propellers go on. But the drone won't fly yet. It'll hang on a hinge, like a door, and you'll teach it to hold still. Bring your glasses. See you there.
