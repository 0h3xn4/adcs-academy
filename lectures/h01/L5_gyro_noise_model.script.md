# h01.L5 The forger

## open | A painting that nobody can tell apart

[open.1 | normal | -]
Imagine a forger. This person wants to paint a picture that looks like an old master. Copying one picture, line by line, isn't the hard part. A machine can do that. The hard part is to paint a new picture, one that never existed, and that every expert believes.

[open.2 | question | -]
What does the forger have to know for that?

[open.3 | normal | -]
Not the picture. The painter. How thick is the brush? How fast is the hand? Which mistakes does the master make again and again? If you know that, you can paint as many new pictures as you like.

[open.4 | normal | labs, Module 5, "Why this lab" | pause]
Today, you're the forger, and your old master is a gyro. This is the third drone lab. It belongs to Module five. You'll build an artificial gyro on your computer, and it should make the same kind of errors as the real one. Not the same errors. The same kind.

[open.5 | normal | labs, Module 5, "Safety" and "Data"]
You don't need any new hardware for this lab. You have the long, quiet file from the last one, and the function that makes the valley. So this time, you work only at the computer. The drone may sleep in its box.

[open.6 | normal | labs, Module 5, "Why this lab" | pause]
And what's it good for? In the next lab, your filter comes onto the drone. The filter carries a small picture of the gyro inside it. If this picture is wrong, the filter is wrong, and it won't tell you. So we test the picture before we hang it on the wall.

[open.7 | key | labs, Module 5, "Acceptance criteria"]
By the end, you'll know the few bricks that make a gyro model. You'll know how to check a model against real data, in a way that's fair. You'll know what it means when the check fails. And you'll know what your filter takes from all of this.

## why | A model isn't a copy

[why.1 | question | -]
Let's begin with an objection. We have three hours of real data. Why don't we just use them? Why do we need a model at all?

[why.2 | normal | -]
Because the file is only one afternoon. If you test your filter with it a hundred times, you test it a hundred times against the same afternoon. The filter may be good on this one, and bad on the next one. You remember the weather from Module five. One day tells you nothing about a forecast.

[why.3 | normal | -]
With a model, you can have a thousand afternoons. Each one is different, and each one could have happened. And you can do things that you cannot do with the real gyro. You can make it twice as bad, and see what your filter does then.

[why.4 | normal | -]
And there's a second reason, and it's the more important one. A Kalman filter doesn't want a file. It wants to know, how strong is the noise, and how fast does the zero point wander. It wants two numbers for each axis. A model is just these numbers, and a rule for how to use them.

[why.5 | normal | Chen et al. 2018, §II.B, p. 3]
What happens if the numbers are wrong? You know both cases from the lecture on honest filters. If you tell the filter that the gyro is better than it is, it gets too sure of itself. If you tell it that the gyro is worse, it gets too scared. And the filter cannot notice it on its own.

[why.6 | key | -]
A file is one afternoon. A model is the character behind it. The filter needs the character, and not the afternoon.

## bricks | Two bricks, and maybe a third

[bricks.1 | normal | -]
So how do you build a gyro out of nothing? You take very few bricks. The art isn't to use many of them. The art is to stop at the right moment.

[bricks.2 | normal | M&C §4.7.1, p. 143, Eq. (4.31a)]
The first line of the model is easy. What the gyro says is the truth, plus the zero point error, plus some noise. The drone lies still, so the truth is zero. What's left are the two errors, added together.

[bricks.3 | normal | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32)]
The first brick is the noise. For each sample, you throw dice. The result has nothing to do with the one before, and nothing with the one after. How strong the dice are, that's your number N, from the left side of the valley.

[bricks.4 | normal | M&C §4.7.1, p. 143, Eq. (4.31b)]
The second brick is the zero point. It also uses dice, but in another way. Here, you don't forget the last value. You take it, and you add a tiny random step. And then another one. So the value goes for a walk. How large the steps are, that's your number K, from the right side.

[bricks.5 | question | -]
Two bricks, two numbers. But last time, we read three numbers from the valley. What about B, the flat bottom?

[bricks.6 | normal | labs, Module 5, "Model"; Hu et al. 2026, §3, pp. 5–6, Eqs. (16)–(17)]
That's where it gets interesting. Two bricks alone make a valley with a rather narrow bottom. The line comes down, and it goes up again. If your real valley has a long, flat floor, then something is missing. For that, there's a third brick. The lab calls it optional.

[bricks.7 | normal | Hu et al. 2026, §3, pp. 5–6, Eqs. (17)–(20)]
It's the random walk again, but with a rubber band. The value takes its random steps, and at the same time, something pulls it gently back to zero. It wanders, but it never goes far. You know this brick from Module five. It's called the Gauss Markov process.

[bricks.8 | question | -]
Then why not take ten bricks? With enough of them, you could follow every little bump in the curve.

[bricks.9 | normal | -]
You could, and it would be a mistake. Many of these bumps are only chance. They belong to this one afternoon. With ten bricks, you'd copy the picture, and not the painter. And each brick has its own numbers, that somebody has to measure, and that can be wrong.

[bricks.10 | key | labs, Module 5, "Model"]
Noise without memory, and a zero point that goes for a walk. If the valley has a long flat floor, add a third brick, a walk on a rubber band. And then stop.

## dice | How strong are the dice?

[dice.1 | normal | -]
Now you sit in front of your computer, and you want to throw the first dice. And here comes the place where most forgers get caught.

[dice.2 | normal | -]
Your number N belongs to the gyro. It doesn't belong to your program. But your program makes a certain number of samples per second. Maybe one thousand, maybe one hundred. So how strong is one single throw?

[dice.3 | question | -]
Suppose that you use the same strength in both cases. The same dice, once a thousand times per second, and once a hundred times. Is that the same gyro?

[dice.4 | normal | -]
No, and you can see why. In one second, the fast one gives you a thousand throws, and the slow one only a hundred. If you average over a second, a thousand throws cancel much better than a hundred. So the slow one looks worse. In our test, by a factor of three point two.

[dice.5 | normal | -]
The gyro hasn't changed. You've only asked it less often. So a good forger changes the strength of the dice when the rate changes. And for the steps of the zero point, there's a rule as well. But it goes the other way round.

[dice.6 | normal | labs, Module 5, task 5]
Which one gets larger, and which one gets smaller? Both rules are in the text of the lab, and you've met the reason in the lecture about discretization. Don't just copy them. Take a sheet of paper, and explain to yourself why they have to be like that. The picture with the bucket in the rain, in Module six, will come back to exactly this point.

[dice.7 | normal | labs, Module 5, "Rules"]
And then the units, once again. Your numbers have a square root of seconds in them, and the simulation wants plain radians per second. The lab says it very clearly. Most of the mistakes in this lab are mistakes with units. Degrees and radians. Hours and seconds. And the root of an hour.

[dice.8 | normal | -]
Here's a quick test for that. Simulate one minute, only with the first brick. Add up the angle, and do it a few hundred times. With the number from our datasheet, the angles should be spread by about zero point zero two degrees. If you get one degree, or almost nothing at all, you've lost a unit somewhere.

[dice.9 | key | labs, Module 5, "Rules" and task 5]
The numbers N and K belong to the gyro. The strength of each throw depends on them, and also on your time step. If you change the rate and nothing else, you've built another gyro.

## twenty | Twenty forgeries

[twenty.1 | normal | -]
The dice are ready. You make one artificial file, three hours long. You calculate its valley, and you put it on top of the real one. They don't match. The left side is fine, but on the right, there's a clear gap.

[twenty.2 | question | -]
Is your model bad?

[twenty.3 | normal | -]
You cannot know that yet. Remember the right side, with only a few windows. There, the curve is wild. If you measured the real gyro again tomorrow, you'd get a different right side, too. So you're comparing one throw of the dice with another one.

[twenty.4 | normal | labs, Module 5, tasks 5 and 6]
So the lab asks you to do it twenty times. Twenty artificial files, with the same numbers, but each time with new dice. Each one gives a valley. And now you have a bundle of twenty curves. On the left, they lie on top of each other. On the right, they spread out like a broom.

[twenty.5 | normal | -]
In our example, look at the noise side, at one second. All twenty curves lie between zero point zero zero two seven seven and zero point zero zero two eight four. They differ by less than three percent. At eighteen minutes, the highest one is more than twice as high as the lowest one. It's the same gyro, with the same numbers.

[twenty.6 | normal | labs, Module 5, task 6]
From this bundle, you make a band. At each window length, you leave out the most extreme values, and you keep the middle ninety percent. Then you draw the real curve on top of it. And now the question is a fair one. Could this curve have come out of my model?

[twenty.7 | normal | labs, Module 5, task 6]
One more thing makes it fair. You use exactly the same function for the real file and for the artificial ones. The same length, the same rate, the same windows. If your function has some small weakness, then it has it on both sides, and it cancels.

[twenty.8 | plain | -]
That's how an expert would do it with paintings, too. You don't compare the new picture with one original. You compare it with everything that the master could have painted.

[twenty.9 | key | labs, Module 5, tasks 5 and 6]
Make twenty artificial files, and draw a band around their valleys. Then ask if the real curve lies inside the band. It doesn't have to lie in the middle.

## judge | The judge has a question

[judge.1 | normal | -]
You look at your picture, and now it can go in different ways. Let's play the detective, and look at four cases.

[judge.2 | normal | -]
In the first case, the real curve stays inside the band nearly everywhere. At one or two points, it just touches the edge. Is that all right? Yes. The band holds only ninety percent. So a few small excursions are normal, even for a perfect model.

[judge.3 | question | -]
In the second case, the real curve follows the band on the left. But on the right, the real one goes up, and all the artificial ones keep falling. What did the forger forget?

[judge.4 | normal | -]
The walk of the zero point. K is too small, or it's missing. We've tried it. Without K, the artificial gyros at eighteen minutes are at least twice as good as the real one. On paper, that would be a wonderful gyro. But it isn't the one in your hand.

[judge.5 | normal | -]
In the third case, the real curve lies below the band, on the whole left side. It has the same shape, but it's shifted. Then N is too large. If N is wrong by a factor of two, almost ninety percent of the points are outside the band. So this test finds a wrong N at once.

[judge.6 | normal | labs, Module 5, task 4]
And in the fourth case, the curve leaves the band only at the very left, at the shortest times. You've met this one already. It's something that you've told the sensor yourself, months ago. Look at your notes from the lab in Module three. The rest is for your report.

[judge.7 | question | -]
Now a harder one. The curve leaves the band somewhere on the right side, and you don't know why. May you just turn the numbers, until it fits?

[judge.8 | normal | labs, Module 5, "Acceptance criteria"]
You can turn them. But then you have to say what you did. The lab gives you a choice for each excursion. Either the curve is inside, or you name the reason. A ramp of the temperature, a step, a door. If you turn a number only to make the picture nice, you've hidden a question. You haven't answered it.

[judge.9 | normal | -]
And a good reason is one that you can test. If you believe that it was the heating, look at the temperature in the file. Or measure again, in a night without heating. If the bump is gone, you were right. If it's still there, you've learned something about your gyro.

[judge.10 | key | labs, Module 5, "Acceptance criteria"]
On the right and too low, the walk is missing. Shifted on the left, the noise is wrong. And for every excursion that's left, you need a reason that you can test.

## limits | What the forgery doesn't show

[limits.1 | normal | -]
Your forgery is good now, and the real curve lies in the band. But a good forger knows what's not in the picture. So let's ask, what have we left out?

[limits.2 | normal | -]
The gyro was lying on a table. It didn't turn, it didn't shake, and it didn't get warm. On the drone, all three will happen. When the motors run, they shake the board. And when the drone turns quickly, other errors show up. A small error in the scale, for example, that you can only see when something turns.

[limits.3 | question | -]
So was all the work for nothing?

[limits.4 | normal | -]
Not at all. You have a floor now. In flight, the gyro will never be better than on the table. If you see more noise there, you can say how much more, and you know that it comes from the flight. Without the quiet night, you couldn't separate the two.

[limits.5 | normal | labs, Module 5, "Model"]
And one error was in your file from the start, and the method didn't show it to you. The fixed zero point, when you turn on the gyro. It cancels when you compare neighbours. But it's real, and it's large. For the filter, this means that it cannot begin with, the zero point is zero, and I'm sure. It has to begin with, I don't know it yet.

[limits.6 | question | labs, Module 5, task 3]
There's one more comparison that the lab asks for. You put your three numbers next to the numbers of the datasheet. What if they don't agree?

[limits.7 | normal | labs, Module 5, task 3]
First you check the units, because that's nearly always the reason. If the units are right, then remember what a datasheet is. It describes a typical sensor, in the laboratory of the maker. Yours sits on another board, with other neighbours, and in your flat. A small difference is normal. A large one is a clue, so go and look for it. But for the filter, you take your own number. It's your gyro that will fly.

[limits.8 | plain | -]
So your numbers describe a gyro that lies still. That's an honest sentence, and it belongs in your report. A model with a known edge is worth more than a model that claims to know everything.

## filter | What the filter takes from it

[filter.1 | normal | -]
Now we come to the reason for all of this. Your filter in Module six. What does it want to know?

[filter.2 | normal | M&C §6.3, pp. 263–264; labs, Module 5, task 7]
For each axis, it carries two things. An angle, and the zero point of the gyro. From one step to the next, both get a bit more unsure. The angle, because the noise walks into it. And the zero point, because it takes its small random steps.

[filter.3 | question | -]
And there's a third effect, one that connects the two. Can you see it?

[filter.4 | normal | -]
If the zero point is wrong, then the angle gets more and more wrong, step by step. So the error of the zero point leaks into the angle. The two errors don't live apart. They belong together, and the filter has to know that. That's why this uncertainty isn't two numbers. It's a small matrix, two by two.

[filter.5 | normal | labs, Module 5, task 7]
You know this matrix. In the lecture, it was called Q d, the process noise for one step. And you've written a function that calculates it from the continuous noise. In the lab, you put in N and K, and your time step, and you get the matrix. The numbers from a quiet night turn into something that your filter can use.

[filter.6 | normal | labs, Module 5, task 7 and "Acceptance criteria"]
And then the lab asks you to do it once by hand, too, with pencil and paper. The two results have to agree in the first twelve digits. That sounds pedantic. But there's a reason.

[filter.7 | question | -]
Why should you calculate something by hand, if you already have a function that works?

[filter.8 | normal | -]
Because the two ways are independent. If your function has a mistake, your pencil doesn't make the same one. When two independent ways lead to the same number, you can believe it. You've seen this idea before. In safety, we called it two walls.

[filter.9 | normal | labs, Module 5, task 7]
At the end, you write the numbers into a small file. For each axis, the noise and the walk, with the units next to them. Nothing else. Your filter on the drone will read this file. And if you buy a new board one day, you do the quiet night again, and you only change this file.

[filter.10 | key | labs, Module 5, task 7]
N and K go through your function, and they become the process noise of the filter. You check it by hand. And you put the numbers into one small file, with their units.

## recap | What stays

[recap.1 | normal | -]
A forger who copies one picture has learned nothing. A forger who knows the painter can paint a thousand new ones. That's the difference between a file and a model.

[recap.2 | normal | -]
You need two bricks. Noise without a memory, and a zero point that goes for a walk. Sometimes there's a third one. The strength of the dice depends on your time step, and that's where most mistakes happen.

[recap.3 | normal | -]
You don't compare one curve with one curve. You make twenty, and you draw a band. If the real curve leaves the band, that isn't a failure. It's a question, and you look for the answer.

[recap.4 | plain | labs, Module 5]
Now it's your turn. Take your long file, and give yourself four to six hours. Begin with the units, and write them down in a table. And save the small file with the numbers in a safe place. You'll need it very soon.

[recap.5 | plain | -]
In the next video, we go back to the board. Your filter leaves the comfortable world of Python, and moves to a chip that's as big as a fingernail. Will it still give the same answers there? We'll let two twins compete against each other. See you there.
