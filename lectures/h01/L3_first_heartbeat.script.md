# h01.L3 The first heartbeat

## open | A phone on the table

[open.1 | normal | Kok et al. 2017, §1.2, pp. 6–7, Fig. 1.6]
Three researchers put a phone on a table. It just lies there. Nobody touches it. Inside the phone, there's a motion sensor, like the one on our drone. And they ask a computer a simple question. Listen to this sensor, and tell me where the phone is.

[open.2 | normal | Kok et al. 2017, §1.2, pp. 6–7, Fig. 1.6]
After ten seconds, the computer has its answer. The phone has turned by a few degrees. And it has moved by several metres. In truth, it's still lying on the table.

[open.3 | normal | -]
Nothing was broken there. That's just what happens when you add up small errors, a hundred times per second, or a thousand times. So if you want to use such a sensor, you have to know it very well. And the first thing that you have to know is, when did it say that?

[open.4 | normal | labs, Module 3, "Why this lab" | pause]
This is the first drone lab. It belongs to Module three. In this lab, nothing flies, and nothing even turns. You build one single line. From the sensor, through your own code, through a cable, into a file on your computer. And you'll use this line until the very end of the course.

[open.5 | normal | labs, Module 3, "Safety"]
It's also the safest lab of all. You need the small board, and a U S B cable. No battery, no motor, no propeller. So you can sit down with a cup of tea, and make as many mistakes as you like.

[open.6 | normal | labs, Module 3, "Rules" | pause]
You write the code yourself, in the language C. I won't show you any code in this video, and I won't tell you which register to write. That's your work, and the datasheet will tell you. What I'll do is show you the map. What comes first, why it's there, and where people fall into a hole.

[open.7 | key | labs, Module 3, "Acceptance criteria"]
By the end, you'll know the whole path of one measurement. You'll know what an interrupt is, and why every number needs a time. You'll know how a file can prove that nothing was lost. And you'll know how to find out which way your sensor is mounted.

## time | Why the time matters

[time.1 | normal | -]
Let's begin with the clock, because everything in this lab turns around it. Imagine that you sit in a car, and you cannot see out. You can only see the speed. Every now and then, somebody calls out a number. Fifty. Fifty. Eighty.

[time.2 | question | -]
How far have you travelled?

[time.3 | normal | -]
You cannot say. You know how fast you were, but nobody told you how long. Fifty for one minute is something else than fifty for one hour. A speed without a time is worth nothing.

[time.4 | normal | Kok et al. 2017, §3.5, p. 26, Eq. (3.57)]
It's the same with a gyro. It gives you a rate, so a turning speed. What you want is an angle. So you multiply the rate by the time between two samples, and you add up all the small pieces. If the time is wrong, the angle is wrong.

[time.5 | normal | -]
Let's put numbers on it. The drone turns with three hundred degrees per second. That's a quick move, but it's normal for a drone. Your code believes that one millisecond has gone by. But in truth, it was two. Then you've just lost zero point three degrees.

[time.6 | question | -]
Zero point three degrees. That doesn't sound bad. Why should you care?

[time.7 | normal | -]
Because it happens again, and again. If one sample in ten gets lost, and nobody notices it, then every turn is measured ten percent too small. You turn by ninety degrees, and your drone believes in eighty one. And no filter in the world can guess that this was a mistake of the clock.

[time.8 | key | Kok et al. 2017, §3.5, p. 26, Eq. (3.57)]
A gyro gives you a speed. Only together with a good time does it become an angle. So every sample needs its own time, and no sample may get lost without a trace.

## alive | Is anybody there?

[alive.1 | normal | labs, Module 3, task 1]
Now let's walk through the lab. The first step has nothing to do with the sensor. You make a small light blink, once per second.

[alive.2 | question | -]
Is that a joke? You want to land a drone, and you begin with a blinking light?

[alive.3 | normal | -]
It isn't a joke. Think about what has to work before this light can blink. The compiler makes code for this chip. The code finds its way through the cable. The chip starts, and it sets up its own clock. And you've found the right pin. If one of these is missing, it stays dark.

[alive.4 | normal | labs, Module 3, task 1]
So the light is a test of the whole workshop. And there's one condition. The blinking has to come from a timer in the hardware, and not from a loop that counts to a big number. The timer is a small clock on the chip that runs by itself. You'll need exactly this clock in a few minutes.

[alive.5 | normal | STM32F405 datasheet, DS8626, §3.13; ArduPilot docs, "GOKU F405 HD 1-2S 12A ELRS AIO V2"]
How does the code get onto the chip? The chip has a small program inside that the factory put there. It can receive new code over U S B. To wake it up, you hold down a button on the board while you plug in the cable. So even if your own code is completely broken, you can always get back in.

[alive.6 | normal | labs, Module 3, "Safety"]
That should make you relaxed. But one thing comes before it. When you buy the board, there's already some software on it. Save it, or write down which version it is, before you load your own. Then you can always go back to the first day.

[alive.7 | plain | -]
The first blink is a big moment. Enjoy it. From now on, this chip does what you say.

## talk | Asking for a name

[talk.1 | normal | labs, Module 3, task 2]
Now we talk to the sensor. The brain and the sensor sit on the same board, a few millimetres apart. Between them, there are four thin lines of copper. This connection is called S P I.

[talk.2 | normal | -]
You can imagine it like two people at a table with a metronome. The brain beats the time. With each beat, it pushes one bit over to the sensor. And with the same beat, the sensor pushes one bit back. Nobody can talk too fast, because there's only one beat, and both hear it. The fourth line is there to say, now I mean you.

[talk.3 | normal | -]
Inside the sensor, there's a long list of small boxes, and each box has a number. They're called registers. In some, you write what the sensor should do. In others, you read what it has measured. The datasheet is the list of all these boxes.

[talk.4 | question | -]
What's the first thing that you say to somebody you've never met?

[talk.5 | normal | labs, Module 3, task 2; ICM-42688-P datasheet, DS-000347, §14]
You ask for the name. And that's possible here. There's one box that always holds the same number. It's called, who am I. No joke, that's its name in the datasheet. You read this box, and you compare it with the number that should be in there.

[talk.6 | normal | -]
This small question is worth more than it looks. If the right number comes back, then the wires are right, the beat is right, and you're talking to the right chip. If you get only zeros, or only ones, then usually nobody has answered at all.

[talk.7 | normal | labs, Module 3, task 2]
And what does your code do if the name is wrong? It stops. It doesn't try to go on, and it doesn't hope. It shows an error with the light, a pattern that you can see from the other side of the room. A drone that isn't sure about its own sensor must never start.

[talk.8 | normal | labs, Module 3, task 2]
Then comes one more test. You write a number into one of the boxes, and you read it back. Is it still there? Good. Now you know that the sensor doesn't only talk. It also listens.

[talk.9 | key | -]
First ask for the name. If the answer is wrong, stop, and show it. Then write something, and read it back.

## setup | How would you like it?

[setup.1 | normal | labs, Module 3, task 3]
The sensor is awake, but it doesn't know what you want. So now you tell it three things. How often should it measure? How wide should its scale be? And how much should it smooth?

[setup.2 | normal | ICM-42688-P datasheet, DS-000347, §5.6]
The first one is easy. We want one thousand measurements per second. This sensor can do it, for the gyro, and for the accelerometer.

[setup.3 | normal | ICM-42688-P datasheet, DS-000347, highlights]
The second one is more interesting. The gyro can work with different scales. With the smallest one, it measures only up to about sixteen degrees per second. With the largest one, it goes up to two thousand.

[setup.4 | question | -]
So why don't we always take the largest one? Then we're always safe.

[setup.5 | normal | -]
Because the number that comes out always has the same number of steps. Think of a ruler with one hundred lines on it. If the ruler is ten centimetres long, you can read a millimetre. If the same hundred lines are spread over ten metres, you can only read ten centimetres. A wide scale is a coarse scale.

[setup.6 | normal | -]
And if you take it too small? Then the drone makes a quick move, and the sensor hits the end of its scale. It says sixteen, sixteen, sixteen, and the drone is turning with three hundred. That's worse than coarse, because it looks like a real measurement. So you ask, how fast can my drone ever turn? And then you add some room.

[setup.7 | normal | labs, Module 3, task 3]
The third one is the filter inside the sensor. It smooths the signal, and that's nice, because the motors will shake the board. But every kind of smoothing takes time. A smooth signal is always a bit late. And you remember from the lectures on control what a delay does to a loop.

[setup.8 | plain | labs, Module 3, task 3]
So there isn't one right answer. There's a choice, and there's a reason. And that's exactly what the lab wants from you. Write down which setting you took, why, and where in the datasheet you found it. In three months, you'll be very glad that you did.

[setup.9 | key | -]
How often, how wide, how smooth. A wide scale is coarse, a narrow scale can hit the wall, and a smooth signal comes late.

## bell | The bell at the door

[bell.1 | normal | -]
So now the sensor has a new number for us, every millisecond. How do we get it at the right moment?

[bell.2 | normal | -]
Imagine that you're waiting for a parcel. You could go to the door every ten seconds, open it, and look. Then you'd get nothing else done, and you'd still be up to ten seconds late. Or you sit down and read a book. And when the parcel comes, the bell rings.

[bell.3 | normal | labs, Module 3, tasks 3 and 4]
Our chip has such a bell. It's called an interrupt. The sensor has one extra line, and when a new measurement is ready, it pulls on this line. The chip drops whatever it's doing. It runs a small piece of your code. And then it goes back to its book, exactly to the word where it stopped.

[bell.4 | normal | -]
But the bell isn't the same as opening the door. You have to stand up, and walk there. The chip needs a moment, too, before your code really begins. That's called the latency. And if it was just busy with something that cannot be interrupted, it takes a little longer.

[bell.5 | normal | labs, Module 3, task 4]
What do you do when you're at the door? There are two things to do. You look at the clock, and you write down the time. And you take the parcel, so you read all the values of the sensor, in one go. The lab tells you exactly in which order. The clock comes first.

[bell.6 | question | labs, Module 3, task 4]
Why does it matter which one is first?

[bell.7 | normal | labs, Module 3, task 4]
I'll leave this one with you, because it's a question that you have to answer in your report. But the story with the parcel is good enough to find it. Play it through in both orders, and look at what's written on your piece of paper.

[bell.8 | normal | labs, Module 3, task 4; STM32F405 datasheet, DS8626, §2]
For the clock, you take one of the timers of the chip. It counts one million steps per second, and it never stops. With a counter of thirty two bits, it runs for more than an hour before it starts again at zero. With sixteen bits, it would start again after sixty five milliseconds. That's why the lab asks for the long one.

[bell.9 | key | -]
The sensor rings, and the chip comes. First you look at the clock, then you read all the values at once. And you keep the work at the door short.

## pack | A letter that cannot lie

[pack.1 | normal | -]
Now there's a measurement, with a time, in the memory of the chip. It has to go through the cable to your computer. That sounds simple. But let's ask what could go wrong on the way.

[pack.2 | normal | -]
You turn on the computer in the middle of the stream. Where does a measurement begin, and where does it end? It's only a river of bytes. Or one byte gets damaged. Or a whole measurement gets lost. You wouldn't see any of these. The numbers would just look a bit strange.

[pack.3 | normal | labs, Module 3, task 5]
So we don't just send the numbers. We put them into an envelope. In front, there are always the same few bytes, and they mean, here begins a new letter. Then comes a counter, that goes up by one with each letter. Then the time. Then the measurements. And at the end, there's a checksum.

[pack.4 | normal | -]
The checksum is an old trick. Take all the bytes of the letter, and calculate one number from them, by a fixed rule. Write it at the bottom. The receiver does the same calculation. If the two results are different, something changed on the way, and the letter goes into the bin.

[pack.5 | question | -]
And what's the counter good for? Think of a book where one page is missing.

[pack.6 | normal | -]
You notice it by the page numbers. After page forty one comes page forty three. So the counter doesn't bring the lost letter back. But it tells you that there was one. And that's the difference between a file that you hope is good, and a file that can prove it.

[pack.7 | normal | labs, Module 3, task 5]
There's one more part. The bell rings every millisecond, but the cable is sometimes busy. So the letters go into a waiting line. New ones come in at the back, and the cable takes them from the front. When the end of the memory is reached, the line goes on at the beginning. So it's called a ring buffer.

[pack.8 | normal | labs, Module 3, task 5]
If the cable is busy for too long, the ring is full. And then something has to be thrown away. You cannot always prevent it. But you must count it. Once per second, the board sends a small report, so many letters were lost. The best number is zero. But an honest three is better than a silent zero.

[pack.9 | normal | labs, Module 3, task 6]
On the other side, there's a small program in Python. It finds the beginning of each letter, it checks the counter and the checksum, and it writes everything to a file, just as it came. Only later, in a second step, does it turn the raw numbers into radians per second. Then you can fix a mistake in the second step, and you don't have to measure again.

[pack.10 | key | -]
Each letter has a beginning, a counter, a time, the data, and a checksum. You keep the raw file. And everything that gets lost is counted.

## axes | Which way is forward?

[axes.1 | normal | labs, Module 3, task 7]
The numbers arrive, and they look good. Now comes a question that sounds silly. Which way is forward?

[axes.2 | normal | ICM-42688-P datasheet, DS-000347, pinout and axes drawing; labs, Module 3, task 7]
The sensor has its own three axes. They're drawn in the datasheet. But somebody has soldered the sensor onto the board in some direction, because it was practical for the wires. Then you've put the board into the drone. So the x of the sensor might point to the left, or to the back.

[axes.3 | normal | labs, Module 3, task 7]
So first, you decide how you name the directions of the drone. The course uses forward, right, and down. Then you find out how the sensor sits. And then you write it down as a matrix, the one that you know from Module one. It takes numbers from the axes of the sensor to the axes of the body.

[axes.4 | question | -]
You've looked at the drawing, and you've made your matrix. Are you sure that it's right?

[axes.5 | normal | labs, Module 3, task 7]
You shouldn't be. It's very easy to get one sign wrong, and a wrong sign looks just as neat as a right one. So we ask nature. The board lies still on the table, and there's one thing that we know for sure. We know where up is.

[axes.6 | normal | Kok et al. 2017, §2.3, p. 10, Eq. (2.3)]
But be careful. What does an accelerometer feel, when it lies still? You'd think, nothing, because nothing moves. But it feels the push of the table, from below. It measures everything that acts on it, except gravity itself. So at rest, the arrow points up, and its length is about nine point eight.

[axes.7 | normal | labs, Module 3, task 7]
And now the test. You hold the board with the nose down. You hold it with the right side down. You turn it upside down. Before each one, you write on paper what you expect, which axis, and which sign. And only then do you look.

[axes.8 | plain | -]
It's important that you write it down first. If you look first, your head will quickly find a reason why this number is right. Everybody's head does that.

[axes.9 | key | -]
The sensor has its own axes, and the drone has others. A matrix connects them. Test it with three tilts, and write down what you expect before you look.

## ten | Ten quiet minutes

[ten.1 | normal | labs, Module 3, task 8]
Now everything is ready for the exam. The board lies on the desk, and for ten minutes, nobody touches it. At one thousand per second, that's six hundred thousand measurements.

[ten.2 | normal | labs, Module 3, task 8 and "Acceptance criteria"]
First, look at the counter. How many are missing? The lab wants a clear answer. Zero. Not a few. And the ring was never full, not even once.

[ten.3 | normal | labs, Module 3, "Acceptance criteria"]
Then, look at the time between two samples. It should be one thousand microseconds, each time. But it won't be exactly that. Sometimes it's nine hundred and ninety eight, sometimes one thousand and three. This trembling is called jitter. The lab allows a spread of five microseconds.

[ten.4 | question | -]
Why do we make a picture of all these intervals? Isn't the average enough?

[ten.5 | normal | -]
No. Imagine that nearly all of them are perfect, but every hundredth one is three times too long. The average looks almost right. But in the picture, you see a second small hill, far away from the first one. And this hill tells you a story. Something blocks your chip, again and again. The average hides it.

[ten.6 | normal | labs, Module 3, task 8; ICM-42688-P datasheet, DS-000347, §4.10]
And then something strange will probably happen. You measure the rate, and you don't get one thousand. You get, let's say, one thousand and six. Did you make a mistake? No. The sensor has a clock of its own, and the chip has another one. The maker of the sensor says that its clock can be off by about one percent.

[ten.7 | normal | -]
One percent of ten minutes is six seconds. So the two clocks could disagree by six seconds after such a short time. Both are sure of themselves.

[ten.8 | question | labs, Module 3, task 8]
And which one is right?

[ten.9 | normal | labs, Module 3, "Acceptance criteria"]
That's one of the questions in your report, so I won't answer it. But the way to the answer is a nice one. What are the two clocks made of? And do you have a third one somewhere, that you trust more than both?

[ten.10 | key | labs, Module 3, "Acceptance criteria"]
Ten minutes, no lost sample, and a spread below five microseconds. Look at the picture of the intervals, and not only at the average. And expect that two clocks never agree.

## still | What a sensor says when nothing happens

[still.1 | normal | labs, Module 3, task 9]
The same file has one more gift for you. The board didn't move. So we know the truth. Whatever the sensor says beyond that is an error, and we can look at it.

[still.2 | normal | Kok et al. 2017, §2.4, p. 12, Example 2.3]
The gyro should say zero. It doesn't. It trembles, and the middle of the trembling isn't zero either. The same thing happened with the phone at the beginning. The trembling is the noise. And the wrong middle is the bias.

[still.3 | normal | ICM-42688-P datasheet, DS-000347, §3.1, Table 1]
How large may this bias be? For our sensor, the maker allows about half a degree per second. That sounds small. Let's see what it does in one minute.

[still.4 | normal | -]
Half a degree, times sixty. That's thirty degrees. After one minute on the table, your drone would believe that it's leaning by thirty degrees, and it hasn't moved at all. And that explains the phone, too.

[still.5 | normal | Kok et al. 2017, §2.4, p. 12, Example 2.3]
Then you look at the accelerometer. Take the average of all three axes, and calculate the length of this arrow. It should be close to nine point eight one. If one of the flat axes isn't zero, there are two possible reasons. The sensor has a bias, or your desk isn't level. From this one test, you cannot tell which.

[still.6 | normal | labs, Module 3, "Acceptance criteria"; Vallado, 4th ed., p. 141, Eq. (3-12)]
The lab allows two percent. You could ask, why not less? One reason is the Earth itself. It pulls with nine point seven eight at the equator, and with nine point eight three at the poles. So nine point eight one isn't a law of nature. It's a good number for the middle.

[still.7 | question | -]
Now you know the bias. So why don't you just subtract it, once and for all, and never think about it again?

[still.8 | normal | Kok et al. 2017, §2.4, p. 12, Example 2.3]
Because it changes. The researchers with the phone looked at that as well. They compared the first minute with the last minute of an hour, and the bias had moved. Not by much. But it had moved, with nobody touching anything. How it wanders is the subject of the next lab.

[still.9 | key | Kok et al. 2017, §2.4, p. 12, Example 2.3]
When nothing moves, you see the errors. The gyro has noise and a bias, and the bias wanders. The accelerometer feels the push of the table, so about nine point eight, upwards.

## recap | What stays

[recap.1 | normal | -]
Let's follow one measurement from its birth to the file. The sensor finishes it, and rings the bell. The chip looks at the clock, and takes the numbers. They go into a letter, with a counter and a checksum. The letter waits in the ring, goes through the cable, and is checked on the other side.

[recap.2 | normal | -]
At each station, there was the same idea. Don't hope that it works. Build it so that you can see it when it doesn't. The name of the chip. The counter. The checksum. The three tilts.

[recap.3 | normal | -]
And you've learned that time is a measurement, too. It has noise, and it has errors, just like all the others.

[recap.4 | plain | labs, Module 3, "Acceptance criteria"]
Now it's your turn. Open the lab for Module three, and read the list at the end first. That's what you want to reach. Then start with the light. Give yourself six to ten hours, in small pieces, and write down which page of the datasheet you've used.

[recap.5 | plain | -]
In the next video, the board does what it likes best. It lies on the table, and does nothing, for three hours. And from these three hours, we'll read the character of your gyro. See you there.
