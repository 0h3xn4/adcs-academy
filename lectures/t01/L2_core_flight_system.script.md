# t01.L2 NASA's core Flight System

## open | The wheels that switched off

[open.1 | normal | Gundy-Burlet 2015, pp. 1, 3]
September, two thousand thirteen. A small space probe leaves the Earth. It's called Ladee, and it's on its way to the Moon. The engineers switch it on, and it wakes up. And right after that, its own software switches off all of its reaction wheels.

[open.2 | question | -]
You know what that means. Without the wheels, the usual control of the attitude is gone. So what would you check first? The wheels? The controller?

[open.3 | normal | Gundy-Burlet 2015, p. 3]
Neither of them. There was a small flag in the data. The software read it as an error, and it reacted as it was told. But the flag was only a warning. The team had misread the document that describes this connection.

[open.4 | normal | Gundy-Burlet 2015, p. 3]
And now comes the part that I like. Nobody wrote a new program for that. The team changed one table, and sent it up. The table says which flags count and which don't. After that, the attitude control was back to normal.

[open.5 | question | -]
Think about that for a moment. How do you build software that you can repair with a table, while it's flying to the Moon?

[open.6 | normal | Gundy-Burlet 2015, pp. 2, 6]
The software of that probe stood on a base that NASA uses again and again. It's called the core Flight System. The short name is C F S. The controllers of Ladee lived inside it, as small programs next to other small programs.

[open.7 | normal | cFS v7.0.1, README, LICENSE | pause]
NASA has published it. You can read every line, and you can run it on your own computer. For this lecture, we did exactly that. We put our own controller on the real C F S, and then we were quite rude to it. I should also say that NASA didn't make this video, and hasn't checked it.

[open.8 | normal | - | pause]
You should know what a controller with a reaction wheel does, from Module six and Module seven. And you should've seen the step from the model to flight code, in Module ten. You don't need to be a programmer.

[open.9 | key | -]
By the end, you'll know where your control law lives on board, and who wakes it up. You'll know how it gets its data. You'll know how to change its gains in flight. And you'll know what really happens when it crashes.

## why | Why nobody wants to start from zero

[why.1 | normal | -]
Let's begin with a simple question. Your control law fits on one page. How much other software does a satellite need, before that page can do anything?

[why.2 | normal | McComas et al. 2016, pp. 3, 4]
Somebody has to read the sensors. Somebody has to receive commands from the ground, and send data back. Files have to be stored. Memory has to be checked. Limits have to be watched. And something has to start all of this in the right order.

[why.3 | normal | McComas et al. 2016, p. 1]
Most of it is nearly the same on every satellite. So of course, people tried to use it again. In the early days, they did it the easy way. They took the software of the last mission, made a copy, and changed the copy. There's a nice name for that. Clone and own.

[why.4 | question | -]
That sounds clever, doesn't it? The old software has already flown. So why did it save so little?

[why.5 | normal | McComas 2015, pp. 45, 48]
Imagine a friend gives you a recipe that always works. But your oven is different, and you don't like nuts. So you change a bit here, and a bit there. And after ten changes, it's a new recipe. You have to bake it and taste it all over again.

[why.6 | normal | McComas 2015, pp. 45, 48]
It was the same with the software. A new computer, a new operating system, and the changes ran through everything. Through the code, through the documents, and through all the tests. Each mission paid for them again.

[why.7 | normal | McComas et al. 2016, p. 1]
So a team at NASA's Goddard center stopped, and looked back at ten years of missions. They asked two things. What is always the same? And what is different each time? The first part became the core. The second part had to stay outside.

[why.8 | normal | McComas 2015, p. 69; McComas et al. 2016, p. 2]
That core first flew in two thousand nine, on the Lunar Reconnaissance Orbiter. That's a probe that takes pictures of the Moon. And seven years later, the team could write that the rules for talking to the core hadn't changed since that launch.

[why.9 | normal | McComas et al. 2016, p. 4]
What does it save? The same team gives an estimate for one satellite of that size. To write everything from zero would take forty nine years of work for one person. To use the finished parts takes about two. It's their own estimate, so take it as a rough size.

[why.10 | plain | -]
Don't copy a program and change it. Find the part that never changes, and leave it alone. That's the idea behind everything that comes now.

## layers | Four layers

[layers.1 | normal | -]
Think of a house. There's the ground. There's a foundation that fits this ground. There's the frame, with water and power. And there are the rooms, where people live. If you move the house to another place, you need a new foundation. But you don't redesign the kitchen.

[layers.2 | normal | McComas et al. 2016, p. 2]
C F S is built like that. At the bottom is the ground. That's the computer board, and its operating system.

[layers.3 | normal | McComas et al. 2016, pp. 2, 3]
On top comes the foundation. It's a thin layer that hides which computer and which operating system you have. An operating system is the program that shares out the time and the memory. Every one has its own way to say, start this, or wait for that. This layer gives them all one language.

[layers.4 | normal | cFE Developer's Guide, §1.2]
Then comes the frame. It's called the core Flight Executive. It offers five services. It starts and stops programs. It carries messages. It reports events. It looks after tables. And it knows what time it is.

[layers.5 | normal | McComas et al. 2016, pp. 2, 3]
And at the top are the rooms. They're called apps, like on your phone. An app is a small program with one job. One stores files. One watches limits. And one of them is your controller.

[layers.6 | question | -]
Now a test for this picture. You develop your controller on your laptop. The satellite has a very different computer. Which layers do you have to change, when you move from one to the other?

[layers.7 | normal | McComas et al. 2016, pp. 2, 3]
Only the ones at the bottom. Your app never talks to the operating system. It talks to the frame, and the frame looks the same everywhere. So the source code of your controller stays as it is. It's translated again for the new computer, and that's it.

[layers.8 | normal | cFS v7.0.1, psp and osal]
We tested this lecture on a normal Linux computer. The same files also hold versions for two operating systems that are used in space. Their names are V X Works, and R tems. We haven't run those. So please don't read our times as times of a space computer.

[layers.9 | normal | cFE User's Guide, Executive Services]
And how does the frame know which apps it should start? From a short text file. One line for each app. Its name, its file, its priority, and what to do if it crashes. If you want another app on board, you add a line. You don't touch the others.

[layers.10 | key | -]
The bottom fits the computer. The frame gives five services. The apps do the work. And your control law is just one app among many.

## bus | Apps that don't know each other

[bus.1 | normal | -]
Now the apps have to work together. The gyro app has a number, and the controller needs it. The obvious way would be a call from one to the other. Hello controller, here's a new value.

[bus.2 | question | -]
What's wrong with that? Well, what happens when a logger wants the same number? And tomorrow, a third one?

[bus.3 | normal | cFE Developer's Guide, §6]
Then the gyro app has to know all of them. And each new listener means a change in the gyro app, and new tests for it. So C F S does it in another way. It's like a newspaper. The gyro app doesn't write letters. It publishes. And whoever is interested has a subscription.

[bus.4 | normal | cFE Developer's Guide, §6.1.1, §6.1.3]
The post office in the middle is called the software bus. Every kind of message has a number. The gyro app says, this is a message with the number of the gyro. It doesn't say who should get it. It doesn't even know who's there.

[bus.5 | normal | cFE Developer's Guide, §6.1.2, §6.3]
On the other side, each app has a mailbox. In C F S, it's called a pipe. When the controller starts, it tells the bus, please put every message with this number into my pipe. That's the subscription. One sentence at the start, and that's all.

[bus.6 | normal | cFS v7.0.1, ccsds_hdr.h]
And what's inside such a message? First, a small header. It holds the number of the message, a counter, and the length. For a measurement, there's also a time. After the header come the numbers themselves. The angle, and the turn rate.

[bus.7 | question | -]
Let's come back to the logger. It wants the gyro messages, too. How many lines do you change in the gyro app?

[bus.8 | normal | -]
None. And none in the controller. The logger subscribes, and from then on, it gets the same messages. That's the real gain. The apps depend on the message, but not on each other.

[bus.9 | normal | -]
You can use that on the ground, too. Take away the app that reads the real gyro. Put a simulator there, that sends the same message. Your controller doesn't notice, and nobody had to change it. That's what we do now.

[bus.10 | normal | t01.L2 verification]
Here's our small satellite. One axis. It weighs in with an inertia of twelve kilogram square metres. A steady torque of one hundredth of a newton metre pushes it. That's more than on a real satellite of this size, and it's on purpose, so you can see the effects.

[bus.11 | normal | t01.L2 verification]
One app plays the satellite. Ten times in a second, it publishes the angle, the rate, and the momentum of the wheel. The controller answers with a torque. We measured the time from the measurement to the answer. In the middle, it was about one ten thousandth of a second. On our Linux computer, as I said.

[bus.12 | key | -]
Publish and subscribe. The sender doesn't know the receivers. So you can add, remove, or replace an app, and the others stay as they were.

## full | When the mailbox is full

[full.1 | normal | cFE Developer's Guide, §6.1.2.1]
So far, this sounds perfect. But a mailbox has a size. If you're away for a month, the postman can't push one more letter in. What does he do with it?

[full.2 | normal | cFE Developer's Guide, §6.1.2.1; cFE User's Guide, Software Bus]
In C F S, there are two limits. The first one is how many messages fit into the pipe at all. The second one is how many messages of the same kind may wait in it. If you don't say anything, that second number is four.

[full.3 | normal | -]
Let's try it. We start a new app, while everything is running. It's a logger, and it's badly written. It needs half a second for each message. But there are ten messages in a second.

[full.4 | question | -]
What do you expect? Does the logger slow down the gyro? Does it slow down the controller?

[full.5 | normal | t01.L2 verification]
We let it run for about half a minute. The satellite sent two hundred and seventy seven messages to it. The logger read sixty. The other two hundred and seventeen were lost. And the controller? It got every single one, on time. It didn't notice anything.

[full.6 | normal | cFE Developer's Guide, §6.1.2.1; cFE User's Guide, Software Bus]
That's by design. The sender never waits for a receiver. When a pipe is full, the message for this pipe is dropped. The bus reports it as an error. And then it goes on.

[full.7 | normal | -]
For a logger, that's sad. But now turn it around. What if your controller is the slow one? Then its pipe fills up. And here's the nasty part. It doesn't get nothing. It gets old messages.

[full.8 | normal | t01.L2 verification]
Think of the line in a small bakery, with room for four people. A new one gets in when somebody leaves, and then waits for all the others. We measured it in our logger. The message that it was reading was about two seconds old. A controller with such numbers steers by the past. And you know from Module six what a delay does to a control loop.

[full.9 | normal | cFE User's Guide, Software Bus]
And nobody tells the sender. There's no receipt on this bus. If something really has to arrive, you have to check that yourself.

[full.10 | normal | cFS v7.0.1, ccsds_hdr.h]
Luckily, the header helps you. Look at the counter. If it jumps from seven to nine, you've lost one. Look at the time. If it's too old, don't believe it. A careful controller looks at both, before it calculates anything.

[full.11 | plain | -]
A slow app hurts only itself. But the bus doesn't promise that every message arrives. So check the counter, and check the age.

## app | Your control law becomes an app

[app.1 | normal | -]
In the simulation, your controller was a function in a loop. State in, torque out. Next step. On board, there's no loop that belongs to you. So how does it live there?

[app.2 | normal | cFS v7.0.1, sample_app.c]
Every app has the same shape. First, it sets itself up. It opens its pipe, it subscribes, it loads its tables. Then it goes into its main loop. And the first thing it does in this loop is, it goes to sleep.

[app.3 | question | -]
To sleep? Isn't that the wrong thing, for a controller?

[app.4 | normal | cFE Developer's Guide, §6.1.2]
No, it's the right thing. It sleeps until a message arrives. While it sleeps, the computer has time for the other apps. An app that asks all the time, is there something new, is there something new, would eat up the time of everybody else.

[app.5 | normal | cFS v7.0.1, sch_lab; McComas et al. 2016, p. 4]
And who sends the message that wakes it up? There's an app for that, too. It's called the scheduler. It's like the conductor of an orchestra. It doesn't make music. It only gives the beat. It has a list that says, this message, ten times in a second. That one, once in a second.

[app.6 | normal | t01.L2 verification]
So this is one cycle of our satellite. The scheduler gives the beat. The satellite app moves the satellite by one step, and publishes the measurement. That message wakes up the controller. It calculates, it publishes the torque, and it goes back to sleep.

[app.7 | normal | -]
Please look at what's inside the controller. It's an error, a rate, and a sum over time. That's the controller you know. Nothing about it is special for space. What's new is only the frame around it.

[app.8 | normal | Cannon 2015; Gundy-Burlet 2015, pp. 2, 6]
On Ladee, that frame was even a separate layer. The engineers for guidance and control drew their controllers as models. A program turned them into C code. And a layer written by hand connected them with the bus. The state estimator was one app, the attitude controller was another one, and a third one gave the commands to the actuators.

[app.9 | normal | -]
There's one thing that you have to add. In our demo, the app that drives the wheel looks at its clock. If no torque command arrives for half a second, it sets the torque to zero. It doesn't keep the last value. You'll see in a few minutes why that matters.

[app.10 | key | -]
Set up, sleep, wake up, calculate, publish, and sleep again. Your control law is the small piece in the middle, and the rest is good manners.

## tables | New gains without a new program

[tables.1 | normal | -]
The satellite flies. And now you see that the gains aren't good. Perhaps a solar panel swings more than expected. You want other numbers. What do you do?

[tables.2 | normal | -]
You could change the program, build it again, test it again, and send it up. For three numbers. That's a big risk for a small change.

[tables.3 | normal | cFE Developer's Guide, §8, §8.1.1]
So numbers like these don't belong into the program. They belong into a table. A table is a small block of numbers, with a name. It lives outside of the code. The handbook of C F S even names the gains of an attitude controller as an example.

[tables.4 | question | -]
But wait. The controller reads this table ten times in a second. What if the new numbers arrive while it's reading? Then it might work with half old and half new numbers. How would you stop that?

[tables.5 | normal | cFE Developer's Guide, §8.1.2]
Think of a theatre with two stages. On one, the play goes on. Behind the curtain, the crew builds the next scene. When everything's ready, the curtain moves, between two sentences. That's how it's done here. There's an active table, and there's a second copy behind it.

[tables.6 | normal | cFE Developer's Guide, §8.1.4, §8.1.6, §8.3.2]
So there are three steps, and each one is a command. Load. The new numbers go into the second copy. Validate. Somebody checks them. Activate. The new numbers take the place of the old ones. And that last step happens when the app says that it isn't reading.

[tables.7 | normal | cFE Developer's Guide, §8.1.6, §8.4.1]
And who's this somebody who checks? You are. You write a short function that gets the new numbers, and says yes or no. Is the gain positive? Is the fastest turn rate below the limit?

[tables.8 | normal | t01.L2 verification]
We tried it. We sent a table with a mistake that you can really make. One gain has the wrong sign. That controller wouldn't slow the satellite down. It would push it faster and faster.

[tables.9 | normal | t01.L2 verification]
The controller looked at the numbers, and said no. Then we tried to activate the table anyway. The answer was clear. It cannot be activated, because it wasn't validated. And the satellite? It kept its attitude, as if nothing had happened.

[tables.10 | normal | t01.L2 verification]
Then we sent the right one. It limits the turn rate to half of the old value. Look at the curve. The first turn is with the old table, at one degree per second. The second turn is with the new one, at half a degree per second. No restart, and no new program.

[tables.11 | normal | t01.L2 verification]
And here's a small trap that we walked into ourselves. After the rejected table, we loaded the good one. The answer was, a load is already in progress. The bad table was still waiting behind the curtain. We had to send it away first. Things like that are good to know before the flight.

[tables.12 | normal | t01.L2 verification]
There's another one. When the app starts again, it loads the table from the file. Your new gains were only in the memory. If you want to keep them, you have to change the file, too.

[tables.13 | key | -]
Numbers that may change belong into a table. Load, validate, activate. And the check is yours, so make it a strict one.

## crash | When your controller dies

[crash.1 | normal | -]
Now we get rude. Everybody writes bugs. Let's see what this system does with one.

[crash.2 | normal | cFE User's Guide, Executive Services]
First, the friendly version. We send a command. Please restart the controller. The app ends its loop, and it's cleaned away with its pipe and its table. Then the frame loads it again, and it starts from the beginning. All the other apps keep running.

[crash.3 | question | -]
How long is the satellite without a controller? A tenth of a second? One second?

[crash.4 | normal | t01.L2 verification; cFS v7.0.1, cfe_es_apps.c]
It was six seconds. I didn't expect that either. The reason is a waiting time. The frame looks once in a second, and it gives an app up to five looks to end in a clean way. These numbers are settings. But if you don't know them, you'll get a surprise.

[crash.5 | normal | t01.L2 verification]
So for six seconds, nobody controlled the satellite. Now you see why the wheel has to stop at zero torque, when the commands stop. Our satellite drifted away by nine tenths of a degree. When the controller came back, it brought the satellite back.

[crash.6 | question | -]
But how did it know where to go? It's a new start. All of its memory is gone. The target, and the disturbance that it had learned. Where did it get them from?

[crash.7 | normal | cFE Developer's Guide, §5.10.3]
From a small safe. It's called the Critical Data Store. It's a piece of memory that survives a restart. In every cycle, our controller puts two numbers into it. The target, and the learned disturbance. After the restart, it opens the safe, and takes them out.

[crash.8 | normal | t01.L2 verification]
And now the same test without the safe. The target was ten degrees. The controller restarts. Its memory is empty, so the target is zero. And with full confidence, it turns the satellite away, by ten degrees. There was no error message. From the view of the software, everything was fine.

[crash.9 | normal | -]
Remember this picture. In this test, six seconds without a controller did little harm. The controller that was alive, and had forgotten its orders, did much more.

[crash.10 | normal | t01.L2 verification; cFS v7.0.1, cfe_psp_exception.c]
Now a real bug. We let the controller divide by zero. The computer stops it at once. The frame looks up what the start file says for this app. It says, restart only this one. And after about seven seconds, the controller was back, with its two numbers.

[crash.11 | question | -]
So can an app never hurt the others? What do you think?

[crash.12 | normal | t01.L2 verification; cFE User's Guide, Executive Services]
It can. We made a second bug. The controller writes to a place in the memory that doesn't belong to it. This time, everything was gone. The whole program ended, with all the apps in it. They share one memory, and there are no walls between them. On many space computers, it's the same.

[crash.13 | normal | cFE Developer's Guide, §5.10.3; cFE User's Guide, Executive Services]
Then only a reset of the whole computer helps. A soft one keeps the safe. A hard one, with the power off and on, clears it. And if the soft resets come too often, C F S makes a hard one by itself. In the version we ran, the limit is two.

[crash.14 | key | -]
A restart costs seconds, so the wheel must be safe without you. Save the few numbers that you can't live without. And never believe that the frame protects you from a bad pointer.

## guard | Protection without the ground

[guard.1 | normal | -]
There's one more thing that we need. The satellite is often alone. For most of an orbit, no ground station can see it. Who reacts, if something goes wrong there?

[guard.2 | normal | cFS v7.0.1, LC and SC]
Two apps do it together. One is a guard, and it's called the Limit Checker. It reads the messages of the others, and compares. The other one is called Stored Command. It has small lists of commands, prepared on the ground. When the guard calls, it runs one of them.

[guard.3 | normal | -]
Let's take a problem that you know from Module seven. A steady torque pushes the satellite. The wheel takes it, and turns faster and faster. At some point, it's full. Before that, you have to unload it, for example with magnetic coils.

[guard.4 | normal | cFS v7.0.1, LC]
So we write two lines into the tables of the guard. The first one says what to watch. Is the momentum of the wheel larger than one newton metre second? The second one says when to act. If that's true three times in a row, run the list with the number three.

[guard.5 | question | -]
Why three times? Why not act at once?

[guard.6 | normal | -]
Because one single number can be wrong. A bit can flip, or a message can be damaged. You don't want to start a safety action for one bad sample. But if you wait too long, it's too late. So this number is a real decision, and it's a decision for you, not for the programmer.

[guard.7 | normal | t01.L2 verification]
We sent no command. We only watched. The momentum climbs, second by second. After one hundred seconds, it crosses the line. The guard counts one, two, three. Then the list starts, and the coils unload the wheel. And during all of this, the controller held the satellite.

[guard.8 | normal | t01.L2 verification]
Our first try failed, by the way. The command in the list had a wrong checksum. That's a small control number, and it tells if a command was damaged. The app refused to send it, and it stopped the list. That was annoying. But it was the right thing to do.

[guard.9 | normal | cFS v7.0.1, lc_action.c, lc_internal_cfg.h]
And there are two traps. After the start, the guard is switched off. That's how it comes from the factory. Somebody has to switch it on. And after it has acted once, this rule only watches, until you arm it again. So it protects you one time, and not forever.

[guard.10 | normal | Gundy-Burlet 2015, pp. 3, 6]
And now think back to Ladee. That's the same kind of machine. A rule in a table looked at a flag, and it did what it was told. The rule was wrong, and not the machine. And because the rule was in a table, it could be changed in flight.

[guard.11 | key | -]
Watch a value, count to be sure, and run a prepared list. It's a simple machine, and it's exactly as clever as the limits you write into it.

## limits | What it does not do for you

[limits.1 | normal | -]
By now, you might think that you download it, add your controller, and fly. So let's talk about what you don't get.

[limits.2 | normal | cFS v7.0.1, README]
The package on the internet is an example. The project says so itself. It hasn't been fully checked as a system for operations. It's a place to start, and not a finished product. All the tests for your mission are your job.

[limits.3 | normal | McComas et al. 2016, p. 5]
Some of the apps in it are only for the lab. The one that receives commands, for example, takes them from a computer network. There's no radio in it, and no protection. You have to write that part yourself, for your radio.

[limits.4 | normal | t01.L2 verification]
It does come with tests. We ran them. One hundred and ninety eight programs, and one hundred and ninety seven of them passed. The last one needs a kind of network that our computer doesn't have. That tells you that the parts work on this computer. It doesn't tell you that your satellite works.

[limits.5 | question | -]
And what does it say about your control law? Is it stable? Does it point well enough?

[limits.6 | normal | -]
Nothing. C F S carries the message, and it doesn't care what's in it. A bad controller on a good system is still a bad controller. The gains, the margins, and the tests from Module ten stay with you.

[limits.7 | normal | McComas et al. 2016, p. 4; STM32F405 datasheet, p. 1]
And it needs space. On one NASA satellite, C F S was a bit less than half of all the flight software, if you count the lines. It took about a third of a memory of two megabytes. For a big satellite, that's fine. The chip in our drone has only one megabyte in total. There, a simple loop is the better choice.

[limits.8 | plain | -]
It gives you the house, with water and power. It doesn't furnish it, and it doesn't check if you can cook.

## recap | The way back

[recap.1 | normal | -]
Let's walk through it once more, and follow one single measurement.

[recap.2 | normal | -]
The scheduler gives the beat. An app reads the gyro, and publishes a message. It doesn't know who's listening. The bus puts it into the pipe of your controller, and your controller wakes up.

[recap.3 | normal | -]
It checks the counter and the age. It reads the gains from a table, that was checked before it was used. It calculates the torque, and publishes it. It puts its two important numbers into the safe. And it goes back to sleep.

[recap.4 | normal | -]
A slow logger loses its own messages, and not yours. A guard watches the wheel, and starts a list when it's needed. And if your controller dies, the frame brings it back, after a few seconds that you have to plan for.

[recap.5 | normal | cFS v7.0.1, README]
If you'd like to see it for yourself, look for the C F S repository of NASA. It's free, and it runs on a Linux computer. Don't start with the code. Start with the start file, and with the messages that appear on the screen. Then stop one app, and watch what the others do.

[recap.6 | normal | -]
In the first lecture of this small series, you met Basilisk. That's a simulation framework from the A V S Lab, at the University of Colorado Boulder. There, you design a control law and test it. Today, you've seen the place where it goes to work. What's still missing is the other end of the radio link. That's the ground system, and it's the topic of the next lecture.

[recap.7 | question | -]
And one question for your own controller. If it had to restart right now, in the middle of a turn, which numbers would you put into the safe?

[recap.8 | key | -]
Good flight software isn't the kind that never fails. It's the kind where a failure stays small, and where you can repair it from the ground, with a table.
