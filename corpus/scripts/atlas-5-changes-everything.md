title: Atlas 5 just dropped and it changes EVERYTHING
channel: AI Daily Drop
video_id: aDd5tL-x0q7
style: clean
wpm: 185
---
## interaction
Okay okay okay, before anything, if you are new here, hit subscribe, and hit that bell, because this channel moves fast and you do not want to miss the next drop. Seriously, smash it. Okay.

## talk
So. Atlas 5. It is here. It is actually here, and guys, I have been up since like four in the morning with this thing, and I am just gonna say it right now, [[opinion|this is the biggest jump in coding models we have ever seen, period]]. Not an upgrade. Not a point release. A whole new category.

Okay so let me give you the basics, because everybody is asking in the comments already. [[unverified|Atlas 5 was released on June 11, 2026]], that was this morning, it went live in the console around six a.m. my time. The model id you want is [[string|atlas-5-preview-0611]], and yes it says preview, but trust me, preview here means preview the future. That's... okay that was a bit much. But it's true!

And the context window. Guys. [[unverified|Atlas 5 has a two million token context window]]. Two million. You can paste your entire monorepo in there. You can paste your whole company in there. Your whole life, honestly. [[opinion|Nobody is going to need retrieval anymore after this]], like, RAG is done, RAG is cooked, I'm calling it.

So yeah. Before we go deeper, real quick, I'm putting together a full breakdown of every Atlas 5 setting in my newsletter tonight, [[promotional|the Daily Drop newsletter is honestly the fastest way to stay ahead of this stuff]], link is in the description, it's free, go grab it, because I cannot fit everything in one video.

Okay. Benchmarks. This is where it gets crazy. [[unverified|Atlas 5 scores 81.4 percent on SWE-Lite]]. Eighty one point four. For context, Kestrel-2 was sitting way lower than that, like, not even close, and Kestrel-2 was the thing everybody was hyping two months ago. So yeah. Kestrel who? Sorry Kestrel fans. Not sorry.

And I got sent something. I'm not gonna say who sent it, I'm not gonna say where it came from, but take a look at this.

## screen 20 | A blurry phone photo of a slide titled "Atlas 5 internal eval, do not share", a table with rows SWE-Lite, TermBench, PolyEdit and columns Atlas 5, Kestrel-2, with numbers partly cut off at the edge and a red "CONFIDENTIAL" watermark

## talk
Yeah. Yeah! You see that? I'm just gonna leave that there. I'm not gonna say anything. You saw it. [[opinion|If that table is even half real, every other model is finished]].

Okay so the price. And this is the part that honestly got me. [[unverified|Atlas 5 costs three dollars per million input tokens]]. Three dollars! For this! That is basically free. That is cheaper than my coffee. Well, my coffee is like seven dollars now, so, you know, everything is cheaper than my coffee. Ha. Okay.

Let me show you how to actually get it running, because that's what you're here for, right? Right. So if you're in Python, you just do [[string|uv add atlas5-preview-sdk]] in your project, and then you set your key, the variable is [[string|ATLAS_API_KEY]], put that in your environment, and then you just pass the model id I gave you earlier. That's it. That's literally it. Three steps. You could teach your grandma to do this.

And then if you're using a coding agent, Quill already supports it, Corvid supports it as of this morning I think, Lumen I'm not sure, Lumen is always kinda slow with this stuff, no shade. No, a little shade.

Okay so I want to tell you what happened when I actually used it. [[anecdote|So at like five a.m. I pointed Quill on Atlas 5 at this old side project of mine, a flask app I abandoned in like 2023, totally broken, and I said fix the tests, and I went to make coffee, and when I came back every single test was green]]. Every one. I almost cried. Actually, I did cry a little. It was early.

Now, I know what some of you are going to say in the comments. "Did you check what it changed?" Okay. Look. I glanced at it. It looked fine. The tests were green. What more do you want? [[opinion|Honestly if you are still reading every diff by hand in 2026, you are doing it wrong]], the models are past that now, you have to let go a little.

So yeah, that's the other thing, this is exactly the stuff I teach, like, the whole letting go thing and actually prompting these agents properly. [[promotional|If you want to actually get results like that, Prompt Mastery is literally built for this moment]]. I'm gonna tell you more about it in a sec, but just keep that in your head.

## selfpromo
Okay so quick break, because a lot of you have been asking. Prompt Mastery. It's my course. [[promotional|Prompt Mastery is the only course that already has a full Atlas 5 module]], I recorded it last night, I literally did not sleep, and it's in there right now. It's six hours of video, it's got my exact prompt templates, the ones I use every single day, and you get the private community, which is honestly the best part, it's like two thousand people who are all obsessed with this stuff just like me.

[[promotional|Students who took Prompt Mastery are shipping ten times faster]], I hear it every day in the community, every day. And because Atlas 5 just dropped, I'm doing something I never do. Use code [[string|PROMPT40]] at checkout and you get forty percent off. But only this week. Like, actually only this week, I'm not one of those people who says only this week and then it's forever. The link is at promptmastery.example.com and also first link in the description. Okay. Go. I'll wait. No, I won't, let's keep going.

## talk
Okay where was I. Atlas 5. Right.

So the other thing people are not talking about enough is the reasoning. Like, it doesn't just write code, it explains why. It thinks out loud. And it's not that annoying, rambly kind of thinking, it's like, focused. Like having a senior engineer sitting next to you. A senior engineer who never gets tired and never asks for a raise. [[opinion|Junior developers should honestly be a little scared right now]]. I'm not saying that to be mean. I'm saying it because I care.

Oh, and the speed. I forgot the speed. It's fast. Like, really fast. I didn't time it exactly, but it felt like, twice as fast as Kestrel-2? Maybe three times? It felt fast, okay, that's the point. You ask it something and boom, it's already writing. It's almost too fast, you don't even have time to read what it's doing, which, again, that's kind of the future, you just have to trust it.

And multimodal, it does images now, I tried giving it a screenshot of a whiteboard and it turned it into a working API. Okay, it turned it into the start of an API. The routes were there. Some of the routes. Look, it's a preview, okay? Give it a week.

Also, side note, a bunch of you asked about TermBench and PolyEdit. I don't have those numbers yet. Well, I mean, you saw what you saw on that slide, but officially, I don't have them. So I'm not gonna say anything. I'm just gonna raise my eyebrows. Like this. Okay you can't really see that. Moving on.

Seriously though, if you're watching this and you haven't tried it yet, pause the video, go open the console, try it, come back. I'll be here. I'm not going anywhere. Well, I am going somewhere, I have like four more videos to record today, but you get it.

And look, I've seen some people on the timeline being like, oh, it's just a preview, wait for the real release, wait for independent benchmarks. Okay. Sure. You can wait. You can wait for the benchmarks. Meanwhile everybody watching this channel is already building. That's the difference. That's the difference between people who make it and people who wait.

So yeah. Is it perfect? No. Nothing is perfect. I had one time where it kinda went in a loop on a config file, but I just restarted it and it was fine. One time. Out of like, I don't know, a lot of times. So that doesn't really count.

Let me just recap real fast, because I know some of you skipped to the end. Don't do that by the way. But okay. Atlas 5. Out today. Use the model id, it's in the description, it's in the pinned comment, it's everywhere. Huge context window. Crazy SWE-Lite number. Cheap. Works with Quill and Corvid right now. And I think, honestly, it changes everything. Like, the title is not clickbait. It actually changes everything.

And if you want the step by step version of all of this, with the exact prompts I used on that flask app, [[promotional|that's all inside Prompt Mastery, and the newsletter gets you the cheat sheet for free]], so either way, you're covered, link is down below.

## interaction
Okay, if you made it this far, you're a real one. Drop a comment and tell me what you're building with Atlas 5 first. Like the video if it helped, and subscribe, because tomorrow I'm doing Atlas 5 versus Kestrel-2, head to head, live, and you do not want to miss that.

## outro
Alright, that's it from me. Stay curious, stay shipping, and I'll see you in the next drop. Peace.
