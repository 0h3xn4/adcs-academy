# h01.L4 Three quiet hours

## open | A balloon with a telescope

[open.1 | normal | Nirmal et al. 2016, §1, p. 1]
In India, a group of astronomers sends balloons into the sky. Below the balloon hangs a small box with an instrument. It looks at the stars from high above the clouds. And that's a cheap way to do it, much cheaper than a satellite.

[open.2 | normal | Nirmal et al. 2016, §1, p. 1]
But the box swings and turns. To point the instrument, they have to know which way it looks. For that, they have a tiny motion sensor that weighs a few grams. The flight takes three to four hours. And in all that time, the sensor makes small errors, and they add up.

[open.3 | question | -]
So what would you do before such a flight? You cannot repair anything up there.

[open.4 | normal | Nirmal et al. 2016, §§3.2 and 3.4, pp. 3–5 | pause]
They put the sensor on a heavy, quiet table. They let it do nothing, and they wrote down what it said. And then they used a method that can take the errors apart, one by one. That's exactly what you do in this lab.

[open.5 | normal | labs, Module 4, "Why this lab"]
This is the second drone lab, and it belongs to Module four. You already have the line from the sensor to the file. Now you let it run for three hours. The board does nothing, and you do nothing. But afterwards, you know your gyro better than its maker does.

[open.6 | normal | labs, Module 4, "Why this lab" | pause]
Why do you need that? In Module six, you'll write a filter, and this filter will ask you two questions about your gyro. How much does it tremble? And how fast does its zero point wander? If you guess, the filter believes your guess. So it's better to measure.

[open.7 | key | labs, Module 4, "Acceptance criteria"]
By the end, you'll know how to take a log that you can trust. You'll understand a curve that's called the Allan deviation, and why it looks like a valley. And you'll know what can fool you when you read it.

## mix | Two errors in one line

[mix.1 | normal | -]
In the last video, we saw the two errors of a gyro that lies still. It trembles. And the middle of the trembling isn't zero, and it wanders slowly.

[mix.2 | normal | -]
Think of a person with a dog on a long leash. The person walks slowly through a park, a bit to the left, a bit to the right. The dog runs around like crazy. And now it's night, and the dog wears a small light. You see only the light. That's your gyro.

[mix.3 | question | -]
You'd like to know two things. How wild is the dog? And how fast does the person walk? But you see only one light. How can you separate the two?

[mix.4 | normal | -]
Here's the idea. If you look only for one second, the person has hardly moved. All that you see is the dog. If you look at the average place of the light over ten minutes, the dog has cancelled itself, because it runs in all directions. What's left is the person.

[mix.5 | normal | -]
So you don't look at the data once. You look at it again and again, each time through a window of a different width. Short windows show you the noise. Long windows show you the wandering. The whole method is only that, done carefully.

[mix.6 | question | -]
Couldn't we simply take the standard deviation of the whole file? That's one number, and every program can do it.

[mix.7 | normal | -]
You could, but it tells you nothing about the time. The dog and the walker are in one pot. And there's something worse. If the person walks on and on, the number keeps growing with the length of your file. You measure for one hour, or for three, and you get two different answers for the same gyro.

[mix.8 | key | -]
A gyro has a fast error and a slow error. You separate them by the time over which you take the average. One single number for the whole file cannot do that.

## allan | Ask the neighbour

[allan.1 | normal | Malkin 2016, abstract and §1, pp. 1–2]
The method has a name, the Allan variance. It's about sixty years old, and it wasn't made for gyros at all. It was made for clocks, for the very best clocks that people can build. And it was David Allan who had the idea.

[allan.2 | normal | -]
A clock that wanders, and a gyro that wanders, are the same problem. You cannot compare it with the truth, because nothing in your room is better. So Allan compares it with itself. How different is it from what it was a moment ago?

[allan.3 | normal | labs, Module 4, "Background"; Malkin 2016, Eq. (6)]
Let's do it step by step. Choose a window, for example ten seconds. Cut the file into pieces of ten seconds. Take the average of each piece. Now you have a list of averages, one after the other.

[allan.4 | normal | labs, Module 4, "Background"; Malkin 2016, Eq. (6)]
Then take each average, and the one next to it. Subtract the two, and square the result. Do that for all the neighbours, and take the mean of all these squares. And then divide it by two. That's the Allan variance for ten seconds. The root of it is the Allan deviation.

[allan.5 | question | -]
Why do we divide by two? It looks a bit like magic.

[allan.6 | normal | -]
It isn't. When you subtract two numbers that both tremble, then the trembling of both is in the result. So the variance of the difference is twice as large as the variance of one. The two takes this back. For pure noise, you get exactly what you'd expect for one single average.

[allan.7 | normal | -]
And here's why neighbours are such a good idea. The person with the dog may walk right through the whole park in three hours. But from one ten second window to the next, there are only a few steps. So the difference stays small, no matter how long your file is.

[allan.8 | normal | labs, Module 5, "Model"]
There's one more gift. The gyro has a fixed error that's there from the moment when you turn it on. Both neighbours have it. So when you subtract them, it's gone. The method doesn't see it at all. It only looks at what changes.

[allan.9 | plain | -]
So the Allan deviation asks one simple question. If I average for this long, how much do two neighbours still disagree?

## valley | Down the hill, and up again

[valley.1 | normal | -]
You've done it for ten seconds. Now you do the same for one second, for a hundred, and for a thousand. For each window, you get one number. Then you draw these numbers in a picture. To the right, the length of the window. Upwards, the disagreement. And both axes count in powers of ten.

[valley.2 | normal | -]
Let's make one together. The computer plays a gyro for us, with the noise from the datasheet of our sensor, and with a slow wandering that I've made up. The file is three hours long.

[valley.3 | normal | ICM-42688-P datasheet, DS-000347, §3.1, Table 1]
At one second, the neighbours disagree by zero point zero zero two eight degrees per second. That's the number from the datasheet. With a window of a hundred seconds, it's about ten times less.

[valley.4 | question | -]
A window that's a hundred times longer, and the error is only ten times smaller. Do you remember why?

[valley.5 | normal | -]
You know that from Module five, or you'll meet it there very soon. If you average pure noise, the error shrinks with the square root of the number of samples. The root of a hundred is ten. So on this kind of paper, the curve is a straight line that goes down, and its slope is minus one half.

[valley.6 | normal | Wheeler et al. 2022, §II, pp. 3–4, Fig. 3]
And then, the line stops falling. It bends, it gets flat, and it goes up again. Why? Because now the window is so long that the person has moved from one window to the next. More averaging doesn't help any more. It makes it worse, because the thing that you average is itself on the move.

[valley.7 | normal | Wheeler et al. 2022, §II, pp. 3–4, Fig. 3]
On the way up, the slope is plus one half. That's the sign of a zero point that takes a small random step again and again. So the picture looks like a valley. On the left side lives the noise. On the right side lives the wandering.

[valley.8 | normal | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16)]
And the bottom of the valley is the best that this gyro can do. If you average for a shorter time, there's too much noise. If you average longer, it wanders away. Often the bottom is wide and flat. That's called the bias instability.

[valley.9 | question | -]
Here's a practical question. In our example, the bottom is at about four minutes. You want to measure the zero point of your gyro before each flight. How long do you leave the drone on the floor?

[valley.10 | normal | -]
About as long as the bottom of the valley says, and not longer. After ten seconds, you still have a lot of noise. But if you wait for half an hour, it doesn't get better. In real life, you'll probably take less than four minutes, because you want to fly. But now you know what this costs you.

[valley.11 | key | labs, Module 4, "Background"]
Noise goes down with a slope of minus one half. The wandering goes up with plus one half. And the flat bottom in between is the best that you can get from averaging.

## read | Three numbers from one curve

[read.1 | normal | labs, Module 4, "Background"]
From this valley, you read three numbers, one for each part. The first one is called N, and it's the strength of the noise. It has a strange name, too. The angle random walk.

[read.2 | normal | labs, Module 4, "Background" and task 7]
You put a straight line on the left side of the valley, with a slope of exactly minus one half. You don't fit the slope. You only shift the line until it lies on the curve. And then you read its height at one second.

[read.3 | normal | labs, Module 4, "Background" and task 7]
The second number is K, the strength of the wandering. It's called the rate random walk. You do the same on the right side, with a slope of plus one half. But this time, you read the line at three seconds.

[read.4 | question | labs, Module 4, "Review"]
At one second for the first one, and at three seconds for the second one. Isn't that odd?

[read.5 | normal | labs, Module 4, "Background" and "Review"]
It is, and you'll have to explain it in your review. So I'll only say where the answer is hiding. Look at the two formulas in the table of the lab. Then ask for each of them, at which time does everything except the letter disappear?

[read.6 | normal | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16)]
But there's one thing that you should notice. At three seconds, the real curve is nowhere near this line. There, the curve is still on the left side, deep in the noise. You read the line, and not the curve. You make the line longer, far beyond the place where you've found it.

[read.7 | normal | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16)]
The third number is B, for the flat bottom. You take the lowest value, and divide it by zero point six six four. That number comes from the mathematics of this kind of noise, and you don't have to learn it by heart.

[read.8 | normal | labs, Module 4, "Rules" and "Background"]
Now the units, and here you have to be awake. The computer wants radians and seconds. The datasheet speaks in degrees, and sometimes in hours. For N, there's even a square root of the time in the unit. This is where most of the mistakes in this lab are made.

[read.9 | normal | ICM-42688-P datasheet, DS-000347, §3.1, Table 1]
So let's do it once. The datasheet of our gyro says, two point eight thousandths of a degree per second, per root hertz. We want degrees per root of an hour. The root of three thousand six hundred seconds is sixty. So we multiply by sixty, and we get about zero point one seven.

[read.10 | plain | -]
And that's a number that you can feel. If you only add up this noise for one hour, your angle is typically wrong by zero point one seven degrees. That's surprisingly little. And that's how you find out that the noise isn't your biggest problem. The zero point is.

[read.11 | key | labs, Module 4, "Background"]
N from the left side, K from the right side, and B from the bottom. You read the fitted line, and not the curve. And you write the unit next to each number.

## first | Test the ruler first

[first.1 | normal | labs, Module 4, task 1]
So you write a small function that makes this curve. And before you give it your precious data, the lab asks you for something else. Test the function first.

[first.2 | question | -]
How can you test it, if nobody knows the right answer for your gyro?

[first.3 | normal | labs, Module 4, task 1]
You use a gyro for which you do know it. One that you've invented. You let the computer make pure noise, with a strength that you've chosen. Then your function has to give you back this strength, and a slope of minus one half. Then you do it with a pure random walk. The slope has to be plus one half, and K has to come back.

[first.4 | normal | -]
It's like a kitchen scale. Before you weigh the flour, you put a bag of sugar on it, and you know that it's one kilo. If the scale says one kilo and three hundred grams, you're glad that you've checked it before the cake.

[first.5 | normal | labs, Module 4, "Acceptance criteria"]
The lab allows an error of five percent. And use the same length and the same rate as in your real file. Then you see at the same time how well the method can work in the best case. If K comes out badly even here, your file is too short. And it isn't the fault of your gyro.

[first.6 | normal | labs, Module 4, "Rules"]
There are finished libraries that can do all of this in one line. You may use one, but only at the end, to compare. If you take it from the start, you'll have a curve, and you won't know what it means. The curve isn't what you're here for.

[first.7 | normal | labs, Module 4, "Background"; Wheeler et al. 2022, §II, Eq. (4)]
And there's one refinement. We've cut the file into pieces, one next to the other. But you can also start a new piece at every single sample. Then the pieces overlap, like tiles on a roof. You use the same data more often, and the curve gets calmer, above all for the long windows. The lab asks for this version. What exactly you gain is a question for your review.

[first.8 | key | labs, Module 4, task 1]
Test the ruler with something that you know. First pure noise, then a pure random walk. And only then your own gyro.

## setup | How to do nothing properly

[setup.1 | normal | labs, Module 4, task 2]
Now to the real log. Three hours of nothing. That's harder than it sounds, because your home isn't quiet. The washing machine starts. Somebody closes a door. A truck goes by. The gyro feels it all.

[setup.2 | normal | labs, Module 4, task 2 and "Safety"]
So put the board on something heavy, on the floor, or on a stone plate. Not next to a fan, and not in the sun. The night is a good time. And because nobody watches it, there's no battery. Only the cable, and nothing near it that can burn.

[setup.3 | normal | labs, Module 4, task 3]
And then you wait. For fifteen minutes, you don't record anything. You let the board warm up.

[setup.4 | question | -]
Why is that necessary? The board doesn't get hot. You can hardly feel it.

[setup.5 | normal | ICM-42688-P datasheet, DS-000347, comparison table]
But the gyro feels it. Its zero point moves with the temperature. For our sensor, the maker names about five thousandths of a degree per second, for each degree of temperature. If the chip warms up by ten degrees, the zero point moves by zero point zero five.

[setup.6 | normal | -]
Is that much? The bottom of our valley was at about zero point zero zero zero three. So these ten degrees move the zero point by more than a hundred times the thing that you want to measure. You wouldn't see your gyro. You'd see your heating.

[setup.7 | normal | labs, Module 4, tasks 2 and 3; ICM-42688-P datasheet, DS-000347, §3.3.2, Table 4]
That's why you also write down the temperature. The sensor has a small thermometer inside, so it costs you nothing. When the line of the temperature is flat, you can begin. And afterwards, you can look if it really stayed flat.

[setup.8 | normal | labs, Module 4, tasks 4 and 5]
Then you start the log, and you leave the room. Three hours at one thousand per second, that's almost eleven million samples. And when you come back, the first thing that you look at isn't the beautiful curve. It's the counter. Were any samples lost? When, and how many?

[setup.9 | key | labs, Module 4, tasks 2 to 5]
A heavy place, no sun, no fan, no battery. Fifteen minutes to warm up. Write down the temperature. And check the counter before you calculate anything.

## fool | How the curve can fool you

[fool.1 | normal | Greenhall 1987, §II.B, p. 203]
The engineers who work with atomic clocks at NASA have used this method for a long time. One of them has written down how you can be fooled by it. And two of his warnings fit our gyro perfectly.

[fool.2 | normal | Greenhall 1987, §II.B, p. 203, item (iv)]
Here's the first one. In your three hours, there's one single jump. Somebody has bumped into the table. Or some samples were lost, and you've added up the rest as if nothing had happened. One jump in millions of samples.

[fool.3 | normal | Greenhall 1987, §II.B, p. 203, item (iv)]
In the curve, this one jump doesn't look like a jump. It makes a clean line with a slope of minus one half. Exactly like noise. So you'd write down a wonderful number for the noise, and it would be the number of one kick against the table.

[fool.4 | question | -]
How do you protect yourself?

[fool.5 | normal | Greenhall 1987, §II.C, p. 203]
You look at the data. Not at the curve, but at the plain line over the time. Your eye finds such a jump in one second. The engineer says it in his paper almost in the same way. Look at the raw data first, or you cannot trust the conclusion.

[fool.6 | normal | labs, Module 4, task 5; Greenhall 1987, §II.B, p. 203, item (ii)]
The second warning is about a slow and steady drift. For example, the room gets warmer all night long. Then the zero point moves in one direction, like on a rail. In the curve, that gives a line that goes up, but steeper, with a slope of plus one.

[fool.7 | normal | -]
So there are two reasons to go up on the right side. Plus one half is a real random walk. Plus one is a ramp, and very often, it's only your heating. If you mix them up, your K is much too large.

[fool.8 | normal | labs, Module 4, "Acceptance criteria"]
And at the far left, there may be a surprise, too. The curve might not follow the line at very short times. Remember that you've told the sensor to smooth its signal. If you ask for the noise within a time that's shorter than this smoothing, you get an answer from the filter, and not from the gyro.

[fool.9 | plain | -]
So the curve is a witness, and a good one. But it only answers what you ask. You still have to look at the raw data, at the temperature, and at the settings.

## sure | How sure is the right side?

[sure.1 | normal | labs, Module 4, task 6]
One last thing. Look at the far right end of the curve. It usually looks wild. It goes up, and down, and up again. What does your gyro want to tell you there?

[sure.2 | question | -]
Mostly nothing. Why is that so? Count how many windows you have there.

[sure.3 | normal | -]
In three hours, you have more than ten thousand windows of one second. So the average over all the neighbours is very solid. But how many windows of eighteen minutes do you have? Ten. And from ten windows, you get nine differences. That's like judging a football team after nine matches.

[sure.4 | normal | labs, Module 4, task 6; Greenhall 1987, §II.A, p. 202, Eq. (5)]
There's a simple formula for the error bar, and it stands in the lab. For ten windows, it gives you about twenty four percent. For three windows, fifty percent. And the author himself calls it naive. Don't use it with fewer than four, he writes. And even then, don't take it seriously.

[sure.5 | normal | labs, Module 4, task 6; Nirmal et al. 2016, §3.2, p. 4]
That's why the lab stops at one tenth of the file. With three hours, the longest window is eighteen minutes. The astronomers with the balloon took the same limit. And it's the reason why you need such a long file. Not because of the noise. You'd see the noise after a minute. You need it for the right side.

[sure.6 | normal | labs, Module 4, task 7]
And if the curve doesn't go up at all, even at eighteen minutes? Then you cannot measure K with this file. And that's a result, too. You write down, it's smaller than this. An honest limit is worth more than an invented number.

[sure.7 | key | labs, Module 4, tasks 6 and 7]
The right side stands on only a few windows. So draw the error bars, stop at one tenth of the file, and if you cannot see the slope, say so.

## recap | What stays

[recap.1 | normal | -]
A gyro that lies still has two errors, the dog and the walker. You separate them with windows of different lengths. For each window, you ask how much two neighbours disagree.

[recap.2 | normal | -]
That gives you a valley. On the left, the noise, going down. On the right, the wandering, going up. And at the bottom, the best that averaging can do.

[recap.3 | normal | -]
Before you believe it, you test your function with an invented gyro. You let the board warm up. You check the counter, and you look at the raw data with your own eyes. And you don't trust the last few points too much.

[recap.4 | plain | labs, Module 4]
Now it's your turn. Write the function, and test it. Then find a quiet night. The work itself takes you five to eight hours, and for a large part of that, the board works, and you don't.

[recap.5 | plain | -]
In the next video, you become a forger. You'll take your three numbers, and build an artificial gyro from them. And if you've done it well, nobody will be able to tell it from the real one. See you there.
