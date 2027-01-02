# How the course works

You always work in the same rhythm. You do not have to remember it:
`adcs-academy next`, or the home screen of the app, tells you the next step.

```text
a day     review what is due (5 to 10 min), then go on with your lesson
a lesson  read or watch → write code → derive on paper → drill
a module  3 to 5 lessons → project → interview questions → exam
```

In the desktop app you use buttons. With Python and git you can use the same
buttons (`adcs-academy app`) or type the [commands](commands.md).

## The parts of a lesson

| Part | What you do | Command |
| --- | --- | --- |
| Recall first | Try problems from earlier lessons that this lesson uses. | `adcs-academy recall m01.L2` |
| Lecture and text | Watch the video, or read the text (10 minutes). Try the figures under "See it". | – |
| Do it: checks | Write the functions in `workspace/`. The check says *what* is wrong, never how to fix it. | `adcs-academy check m01.L1` |
| Worked example | Three lessons of Module 1 have one (L1, L3 and L4): first all steps, then the last steps are yours. | `adcs-academy worked m01.L1` |
| Derive it | Derive a formula on paper, then type your final result. Any equivalent form is right. | `adcs-academy derive m01.D1` |
| Drill it | Short number problems, for pen and calculator. | `adcs-academy drill m01.L1` |
| Check yourself | Answer the questions from memory, then compare with the key points. | `adcs-academy selfcheck m01.L1` |

You know a lesson already? The entry test (`adcs-academy entry m01.L2`) has one
problem per concept. A full pass does the drill step.

## Practised and learned

- A lesson is **practised** when all its checks pass and you finished its
  derivations and drills.
- It is **learned** when you answer its concepts again correctly on a review
  day, a day or more later.

`adcs-academy status` and the home screen show both.

## Reviews

Each concept comes back after 1, 3, 7, 16, 35 and 80 days, with new
numbers. A concept that you miss comes back sooner. Do the review each day
that you study: `adcs-academy review`, a few minutes.

**Why reviews come back later, and why they feel hard** (`adcs-academy why`)

- Spaced practice: you remember longer when you practise a topic again after a gap than when you practise it the same amount in one sitting (Cepeda et al., 2006).
- Testing: to recall an answer yourself and then check it helps memory more than to read the text again (Roediger and Karpicke, 2006; Dunlosky et al., 2013).
- Mixed review: problems from different lessons in one session make you choose the method yourself, as in an exam (Rohrer and Taylor, 2007).
- Hard is useful: gaps, recall and mixing feel slower, but they often give better results later. Bjork (1994) calls them desirable difficulties.

<details>
<summary>References</summary>

N. J. Cepeda, H. Pashler, E. Vul, J. T. Wixted, D. Rohrer: Distributed practice in verbal recall tasks. Psychological Bulletin 132(3), 2006, 354-380. H. L. Roediger, J. D. Karpicke: Test-enhanced learning. Psychological Science 17(3), 2006, 249-255. J. Dunlosky, K. A. Rawson, E. J. Marsh, M. J. Nathan, D. T. Willingham: Improving students' learning with effective learning techniques. Psychological Science in the Public Interest 14(1), 2013, 4-58. D. Rohrer, K. Taylor: The shuffling of mathematics problems improves learning. Instructional Science 35, 2007, 481-498. R. A. Bjork: Memory and metamemory considerations in the training of human beings. In J. Metcalfe, A. Shimamura (eds.): Metacognition, MIT Press, 1994, 185-205.

</details>

## The project

When all lessons of a module are practised, you do its
[project](../projects/README.md): a small piece of engineering work that
you can show to others. Your files go in `projects/m01/`, `projects/m02/`
and so on.

## The module exam

`adcs-academy exam m01`, "Take the exam" on the home screen, or the Exams tab of
the phone app. It takes about 40 minutes and needs no network.

It asks 10 questions from all lessons of the module:

- 5 problems with new numbers, aimed first at your 2 weakest concepts,
- 2 derivations: you type the final expression,
- 3 sets of statements: a situation, and 4 statements to mark true or
  false.

A problem or a derivation gives 2 points or 0. A set of statements gives 2
points for 4 of 4 right, and 1 point for 3 of 4. The result is out of 10.
**7 or more passes** and opens the next module.

There is no feedback during the exam. The report at the end names your gaps
and the lessons to read again, never the answers. So the next try stays
useful. Type `?` for "I don't know"; `q` stops the exam without a record.

## Your progress and your privacy

You can set a weekly goal in minutes: "Set a weekly goal" on the home screen, or
`adcs-academy goal 120`. The time in drills, reviews and exams counts.

Your results are in the folder `progress/`. They stay on your computer: git
ignores the folder, and ADCS Academy does not send your results anywhere. Copy
the folder to keep a backup.

## Optional extras with Claude Code

No part of the course needs Claude. If you have
[Claude Code](https://claude.com/claude-code), these commands in your course
folder give you an outside view:

| Command | What you get |
| --- | --- |
| `/examine m01` | An oral exam with 6 questions. A pass also opens the next module. |
| `/examine m01 project` | A review of your module project against its acceptance criteria. |
| `/mock-interview m01` | A 30-minute technical interview for a GNC job. |
| `/grade-derivation m01.D3 <photo or .tex>` | Your derivation graded step by step. It names the first wrong step only. |

In this repository Claude is an **examiner only**. It does not explain
lessons or fix your code ([CLAUDE.md](../CLAUDE.md)). That is on purpose:
the skill must be yours.
