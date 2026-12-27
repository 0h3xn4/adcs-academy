# h01.L2 Safety first

## open | One moment

[open.1 | normal | Crahay et al. 2021, BMJ Case Reports 14(3), e238316]
A man of sixty flies racing drones. He isn't a beginner. He has done it for a long time, and he knows his machine. On this day, he's alone at the controls, and he wants to land. That's all. Just land.

[open.2 | normal | Crahay et al. 2021, BMJ Case Reports 14(3), e238316]
The drone comes towards him, and he loses control of it. There's no time to step aside. The propellers hit him in the face. They cut his forehead, his eyelid, and his eye.

[open.3 | normal | Crahay et al. 2021, BMJ Case Reports 14(3), e238316]
The doctors wrote about this case in a medical journal. At first, he could only see with this eye that a hand was moving. Later, it saw at six metres what a healthy eye sees at thirty. And he told them what his mistake was. He knew the safe distance. He just hadn't kept it.

[open.4 | normal | -]
That sentence is the reason for this video. He knew. Most accidents don't happen because somebody has never heard of the danger. They happen because on this one day, just this once, the rule seemed unnecessary.

[open.5 | normal | hardware guide, "Why a small whoop"]
Our drone is much smaller than his. It weighs fifty grams, and its propellers sit in plastic rings. That makes many things harmless. But it doesn't make everything harmless. It has a battery that can burn. And it has something that no racing drone has. Software that you've just written.

[open.6 | normal | - | pause]
So in this video, there are no formulas. We go through the few things that can really hurt you, or your home. For each one, I tell you what happens, and why. And then we make a habit out of it, one that also works on a day when you're tired.

[open.7 | key | -]
By the end, you'll know how to treat the battery, and when the propellers come off. You'll know what the kill switch does, and what it doesn't do. You'll know what the drone has to do alone when something breaks. And you'll have a short list that you go through before each session.

## swiss | Three walls

[swiss.1 | normal | -]
Let's begin with a way of thinking. Imagine that you have a small child, and there's a pond in the garden. You tell the child, don't go near the water. Is that enough?

[swiss.2 | normal | -]
Of course not. You also build a fence. And you also stay close when the child plays outside. Each of the three can fail. The child forgets. The gate stays open. You look at your phone. But all three on the same afternoon, that's rare.

[swiss.3 | normal | -]
That's how safety works, on a launch pad and on your desk. You never trust one single wall. You build several, and they must not depend on each other.

[swiss.4 | question | -]
That last part is important. When would two walls depend on each other?

[swiss.5 | normal | -]
When the same thing breaks both of them. Suppose that your code has a limit for the motors, and your code also has an emergency stop. That looks like two walls. But if the code hangs, both are gone. So it was only one wall, painted twice.

[swiss.6 | normal | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules"]
For our drone, there are three real walls. The first one is distance and plastic. Rings, glasses, a stand, a string. They work without electricity. The second one is your hand on the kill switch. And the third one is the software that watches itself.

[swiss.7 | key | -]
Build more than one wall, and make sure that one mistake cannot break two of them. The best walls work without any software.

## battery | The strongest part of the drone

[battery.1 | normal | -]
Now to the part that people underestimate the most. It's silver, it's light, and it looks like chewing gum. The battery. Let's see what's in there.

[battery.2 | normal | -]
Five hundred and eighty milliampere hours, at about three point eight volts. If you multiply that, you get two point two watt hours. That's about eight thousand joules. With this energy, you could lift the drone itself, with its fifty grams, sixteen kilometres high.

[battery.3 | normal | MIT EHS, "Lithium Battery Safety Guidance", pp. 8–9]
Normally, this energy comes out slowly, through the wires. But if the inside of the cell gets damaged, it can come out all at once. The cell gets hot. The heat makes the reaction faster. And the faster reaction makes more heat. This is called thermal runaway, and at the end, there's smoke, or fire, or both.

[battery.4 | question | -]
What could start such a thing? Take a moment, and try to find three reasons.

[battery.5 | normal | MIT EHS, "Lithium Battery Safety Guidance", pp. 5, 6, 8]
Too much charge. A short circuit, for example when a screwdriver touches both contacts. And damage from outside, so a crash, a pinch, or a hole. And there's one ugly detail. After a crash, you may see nothing. And the fire can still come hours later, or even days.

[battery.6 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 5]
There's one sign that you can always trust. When a cell goes bad, it can swell up. Then it feels like a small pillow. If you see that, it's over. You don't charge it again, not even once. And you don't poke a hole into it.

[battery.7 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 6; labs, Module 7, "Safety rules"]
Most of the care is needed while you charge. So here's how you do it. You charge in the safety bag. The bag stands on something that cannot burn, like tiles, or a stone plate. Never on a carpet, and never on the sofa. And you stay in the room. You don't go shopping, and you don't go to bed.

[battery.8 | normal | buying guide, "Before you order", point 8; MIT EHS, "Lithium Battery Safety Guidance", p. 6]
And you check the charger. Our cells are of the high voltage kind, and they're full at four point three five volts. If your charger has a switch for this, look at it every time. And never use this setting for a normal cell. That one is full at four point two, and everything above it is too much.

[battery.9 | question | -]
You've finished for today, and there are two full batteries left. The next session is in three weeks. What do you do with them?

[battery.10 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 7]
You don't leave them full. A lithium cell doesn't like to be stored with a full charge. About three point eight volts is a good value for the shelf. So you use some of the energy first, or you let the charger do it, if it can. And the contacts get a cover, so that nothing metal can touch both of them.

[battery.11 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 11]
At the end of its life, a battery never goes into the normal waste. You bring it to a place that collects batteries. And if it's damaged, you say so, because a damaged one is handled as dangerous waste.

[battery.12 | key | MIT EHS, "Lithium Battery Safety Guidance", pp. 5–7]
Charge in the bag, on a surface that cannot burn, with the right setting, and stay in the room. A swollen cell is finished. And for the shelf, half full is better than full.

## props | When do the propellers come off?

[props.1 | normal | -]
Now the propellers. On our drone, a blade weighs almost nothing. But it's fast. So let's calculate how fast.

[props.2 | normal | -]
The propeller is forty five millimetres wide. In one turn, the tip travels about fourteen centimetres. Now let's say that it turns forty thousand times per minute. That's six hundred and sixty seven turns per second. So the tip flies with ninety four metres per second. That's almost three hundred and forty kilometres per hour.

[props.3 | normal | University of Florida IFAS, AE560]
A thin piece of plastic at this speed is a knife. In the United States, researchers looked at the drone injuries in the emergency rooms of hospitals, over several years. Almost three quarters were cuts. And what was hurt most often? The fingers.

[props.4 | question | -]
Think about that for a moment. Not the face, and not the legs. Why the fingers?

[props.5 | normal | -]
Because that's what you use to reach for it. The drone lies on the table, and something doesn't work. You pick it up, you plug something in, and in this moment, a motor starts. You weren't flying at all. You were repairing.

[props.6 | normal | hardware guide, "Test stands before free flight"; Betaflight docs, "Motors Tab"]
So here's the most important rule of the whole project. At the desk, the propellers are off. Not only when you test the motors. Always. When you connect a battery at the desk, there's no propeller on the drone. The big open flight software that hobby pilots use says the same, in its own manual.

[props.7 | normal | -]
This rule costs you two minutes, each time. And it makes a whole group of accidents impossible. Your code can do what it wants. It can start all the motors at full power in the middle of the night. A motor without a propeller is only a small noise.

[props.8 | normal | hardware guide, "Test stands before free flight"; labs, Module 7, "Safety rules"]
So when do they go on? Only when the drone is fixed to something, to the hinge, to the ball, or to the string. Not before, and not just to try it quickly.

[props.9 | normal | hardware guide, "Rules and safety"; Crahay et al. 2021, BMJ Case Reports 14(3), e238316]
And whenever they're on, you wear the safety glasses. Everybody in the room does. A blade can break, and nobody knows where the piece will fly. The doctors from our story recommend exactly that, for the pilot, and for the people nearby.

[props.10 | plain | -]
You can also think of it like that. A finger heals. An eye often doesn't. The glasses cost about four euros.

[props.11 | key | -]
At the desk, the propellers are off. They go on only when the drone is fixed, and then everybody wears glasses.

## kill | The switch, and what it cannot do

[kill.1 | normal | -]
The next wall is the kill switch. You know it from the last video. You flip it, and the motors stop. That sounds like a perfect solution for everything. It isn't.

[kill.2 | question | -]
The drone hovers at one metre twenty, and something looks a little strange. You flip the switch. What happens next?

[kill.3 | normal | PX4 Guide, "Safety Configuration", Kill Switch]
It falls. The manual of P X four, a flight software that many people use, says it with an exclamation mark. If the vehicle is flying, it will start to fall. After half a second, our drone hits the floor, with almost five metres per second. That's about as fast as you ride a bicycle.

[kill.4 | normal | -]
For a drone of fifty grams, over a blanket, that's fine. You lose a propeller, or nothing at all. And it's always better than a drone that flies into somebody's face. So when you're in doubt, flip it. Don't try to save the drone. You can buy a new one.

[kill.5 | normal | labs, Module 7, "Safety rules"]
But a switch that you've never tried isn't a switch. It's a hope. So at the start of every session, you take the propellers off, you arm the motors, and you let them run. Then you flip the switch. All four have to stop at once. Only after that do you begin.

[kill.6 | question | -]
You tested it yesterday, and it was fine. Nobody has touched the drone since then. Do you really have to do it again?

[kill.7 | normal | -]
Yes. Maybe you've loaded new code last night, and forgotten it. Maybe the battery of the remote control is low. Maybe something came loose in the box. You test it because you don't know what has changed. If you knew, you wouldn't need a test.

[kill.8 | normal | labs, Module 7, "Safety rules"; hardware guide, "Rules and safety"]
There's a sentence for this in the lab, and it's a good one to learn by heart. No kill switch, no test. If it doesn't work, the session is over before it has begun. You put the drone away, and you look for the reason.

[kill.9 | normal | labs, Module 10, "Safety rules"]
And in the later labs, one person holds the remote control, and does nothing else. That's the safety pilot. If you're alone, that's you. So don't look at the laptop while the drone is in the air. The diary writes everything down anyway.

[kill.10 | key | PX4 Guide, "Safety Configuration", Kill Switch]
The kill switch makes the drone fall. That's what you want when you're in doubt. Test it at the start of every session, without propellers.

## alone | When nobody has time to react

[alone.1 | normal | -]
You need a moment to notice something, to understand it, and to move your finger. That's a good part of a second, and often it's more. So for the really fast problems, your hand is too slow. That's the job of the third wall. The software has to watch itself.

[alone.2 | normal | PX4 Guide, "Safety Configuration", Failsafes]
Such an automatic reaction is called a failsafe. It has two halves. First, something that you can detect. And second, what the drone does then. In professional flight software, there's a whole list of them.

[alone.3 | normal | labs, Module 7, "Safety rules"]
On the test stand, our list is short. The radio link is lost. The filter says that it doesn't trust itself any more. Or the drone leans too far. In all three cases, the motors go off.

[alone.4 | question | labs, Module 10, "Safety rules"]
On the stand, that's easy. The drone cannot fall. But what about free flight? If the radio link breaks at one metre, is it a good idea to cut the motors?

[alone.5 | normal | labs, Module 10, "Safety rules"]
No, because then you turn a small problem into a crash. The drone is fine. It has only lost contact with you. So in the air, there are two groups. When control is really lost, or when you flip the switch, the motors go off. For everything else, the drone keeps itself level, takes back the thrust a little, and comes down gently.

[alone.6 | normal | -]
You know this from an airplane. When one instrument fails, nobody turns off the engines. The crew lands at the next airport. A failure that doesn't stop you from flying isn't a reason to stop flying. It's a reason to land.

[alone.7 | normal | labs, Module 9, "Safety rules"; labs, Module 10, "Safety rules"]
So what belongs to this second group? The laser sends no new height for a tenth of a second. The drone climbs higher than a limit, for example one and a half metres. Or the radio link is gone. For each of these, you decide the reaction at your desk, with a cup of tea, and not in the moment when it happens.

[alone.8 | normal | labs, Module 9, "Safety rules"]
And there's one trap that has caught many beginners. The drone sinks too fast. Your first idea might be, something's wrong, so less power. But less power makes it sink even faster. When it sinks too fast, it needs more thrust, and not less.

[alone.9 | normal | labs, Module 10, "Safety rules"]
And then you test them all, on the bench, without propellers. You cover the laser with your finger. You turn off the remote control. You tilt the drone with your hand until it gives up. Each time, you look at the motors, and you write down what they did. A failsafe that nobody has tested is only a comment in your code.

[alone.10 | key | labs, Module 10, "Safety rules"]
When control is lost, the motors go off. When only a part fails, the drone lands gently. Decide it at the desk, and test every case without propellers.

## room | A room, a string, and a blanket

[room.1 | normal | labs, Module 9, "Safety rules"]
Now let's prepare the room. You need a free area of at least three by three metres. On the floor, there's something soft. No lamps that hang down, no glasses on the shelf, and no cat.

[room.2 | normal | hardware guide, "Test stands before free flight"]
The drone is on a string. For fifty grams, a thin one is enough, and it's tied to something heavy. What does the string do? It draws an invisible bubble around the heavy thing. Inside, the drone can be. Outside, it cannot. And you stand outside.

[room.3 | question | -]
So how long may the string be? What does it depend on?

[room.4 | normal | -]
On the distance to you, and to the walls. If the string is one metre long, then nobody comes closer than, let's say, one metre and a half. And don't forget that the bubble also goes up. A drone that shoots to the ceiling is just as unpleasant as one that flies to the side.

[room.5 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
And now something that you won't find in most guides. Look at the colour of your blanket. The laser measures the light that comes back from the floor. A white surface sends back a lot. For a white one, indoors, the maker promises at least one metre twenty, and typically two metres.

[room.6 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
For a dark grey one, it's typically only eighty centimetres. And our drone wants to hover exactly there, at eighty centimetres, and later higher. So over a dark blanket, the drone could suddenly lose its height, just because the floor is dark.

[room.7 | plain | -]
So take a light one. An old white sheet over a soft blanket does the job. And it should have a pattern, or a few dark patches, because the small camera needs something to look at. You'll measure all of that yourself in the lab for Module nine, before anything flies.

[room.8 | normal | labs, Module 9, "Safety rules"]
And then there's one rule for the session itself. One change per flight. You change one number, you fly, you look at the diary. If you change three things, and it gets better, you don't know why. And if it gets worse, you don't know that either.

[room.9 | key | -]
Three by three metres, a soft and light floor, a string that's shorter than your distance, and nobody inside the bubble. And only one change per flight.

## law | What does the law say?

[law.1 | normal | hardware guide, "Rules and safety"]
Let's talk about the rules for a minute. All the flights in this course happen indoors, on a string. But maybe one day, you open the door to the garden. So you should know what changes then.

[law.2 | normal | LBA, "UAS-Betreiberregistrierung"]
In Germany, somebody who operates a drone has to register with the aviation authority, when the drone weighs two hundred and fifty grams or more. Below that, you also have to register if there's a camera on board, or another sensor that can record people. Our drone weighs fifty grams.

[law.3 | question | -]
But wait. There's a small camera on it, the one that looks at the floor. Does it count?

[law.4 | normal | buying guide, "Rules in Germany"; LBA, "UAS-Betreiberregistrierung"]
The rule is about sensors that can record personal data. Our camera sees a tiny patch of the floor, and it gives only a movement. So it's reasonable to think that it doesn't count. But I'm not the authority. Before you fly outside, ask them. It's one e-mail.

[law.5 | normal | § 43 (2) LuftVG; buying guide, "Rules in Germany"]
The second rule is stricter, and it surprises many people. In Germany, whoever keeps an aircraft needs liability insurance. The paragraph names no lower limit for the weight, so a drone of fifty grams needs it as well. Some private insurance contracts include drones, and some don't. So read yours, or call them.

[law.6 | normal | EASA FAQ, "I build my own drones"]
And there's a rule for people who build their own drone. Below two hundred and fifty grams, you may fly it in the easiest group, called A one. But only if it cannot fly faster than nineteen metres per second. You built it, so nobody else can tell you how fast it is.

[law.7 | normal | Transpordiamet (Estonian Transport Administration), drone FAQ; buying guide, "Rules in Germany"]
And indoors? The authority in Estonia, for example, writes that the European drone rules don't cover flights inside a building. For Germany, we haven't found such a clear sentence. So our guide says it honestly. That wasn't verified. Ask your insurance company if your tests at home are covered.

[law.8 | plain | -]
Rules change, and a video doesn't. I've told you what I found in December twenty twenty six. The links are in the buying guide. Before you go outside, open them, and read what's there on that day.

[law.9 | key | -]
You need insurance, also for fifty grams. Registration begins at two hundred and fifty grams, or with a camera. And before you fly outdoors, you check the rules again.

## list | One page

[list.1 | normal | -]
Now we put all of it on one page. Pilots have flown for thousands of hours, and they still read a list before each start. Not because they don't know it. They read it because everybody forgets something, some day.

[list.2 | normal | -]
Before you begin. Is the area free, and is everybody outside the bubble? Is the battery flat, not swollen, and without any marks? Are the glasses on your nose, and not on your forehead?

[list.3 | normal | labs, Module 7, "Safety rules"]
Then the test without propellers. You arm, the motors run, you flip the switch, and they stop. Then you disconnect the battery. And only then, you put the propellers on.

[list.4 | normal | labs, Module 7, "Stage 0"]
When they're on, you look at each one. Is the shape right for the direction in which its motor turns? Remember, this is the mistake that the test without propellers cannot find.

[list.5 | normal | labs, Module 10, "Safety rules"]
Then you say out loud what you expect to see. It'll climb to eighty centimetres, and it'll stay there for thirty seconds. If something else happens, you don't watch it with interest. You flip the switch.

[list.6 | question | -]
And what's the last point of the list, after the flight? People forget this one most often.

[list.7 | normal | -]
You disconnect the battery. As long as it's plugged in, the drone is alive, and it can start. Then you touch the battery. It may be warm, but it shouldn't be hot. And before you charge it again, you let it cool down.

[list.8 | plain | -]
Print this page, and put it on the wall next to your desk. And if you catch yourself thinking, just this once, then remember the man at the beginning. He knew the rule, too.

[list.9 | key | -]
Room, battery, glasses. Switch test without propellers. Then the propellers, and a look at each one. Say what you expect. And at the end, battery out.

## recap | What stays

[recap.1 | normal | -]
Let's look back. You build several walls, and one mistake must not break two of them. The first walls are made of plastic and distance. The second one is your hand. The third one is the software.

[recap.2 | normal | -]
The battery holds a lot of energy, so it gets a bag, the right charger, and your company. The propellers are knives, so they come off whenever the drone isn't fixed to something.

[recap.3 | normal | -]
The kill switch makes the drone fall, and that's all right. And in the air, a small failure isn't a reason to fall. It's a reason to land.

[recap.4 | plain | -]
Now it's your turn. Before the first propeller goes on, read the safety rules in the lab for Module seven. Then write your own list, for your own room, on one page. And show it to the people you live with. They should know what the silver bag is for.

[recap.5 | plain | -]
In the next video, we start to work, and it's completely harmless. There's one small board, one cable, and no propeller far and wide. We'll wake up the motion sensor, and we'll make its heart beat, a thousand times per second. See you there.
