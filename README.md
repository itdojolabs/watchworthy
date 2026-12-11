# watchworthy

## The last time

One Tuesday in November a friend dropped a link in our team chat with one line: "you have to watch this before Thursday." It was a 47-minute video called "I tested every AI coding agent so you don't have to." I put it on at 1.5x over lunch.

The first six minutes were the creator's setup and a story about their cat. Then came a four-minute read for a VPN. Around minute 31 the video finally showed the thing my friend meant, a config flag that stops the agent from rewriting your tests. I typed it into my notes from memory while the creator kept talking, got one character wrong, and lost twenty minutes the next morning finding out why it did nothing.

The video also said one agent "scores 20 points higher on every benchmark." I repeated that in Thursday's meeting. Someone asked which benchmark. I had no idea, and when I went back to check, the number was the creator's opinion with a chart behind it, and nobody had published it.

Add it up and that video took about 35 minutes of lunch and 20 minutes of the next morning to give me one flag and one claim I shouldn't have repeated. It happens every week. Each model release brings a dozen of these videos into the chat, and I open three or four of them. That's two to three hours a week, and most of it is sponsor reads and intros.

I've tried the obvious fixes. YouTube's own summary and a transcript pasted into a chatbot both hand back a tidy paragraph, and the tidiness is what hurts. The paragraph rounds the flag off to "a setting that protects your tests," and it states the creator's opinion in the same voice as the demo. I still can't tell whether the 47 minutes were worth it.

I've never had a free weekend to build something better. Every time I open Claude Code and type "make an app that..." I stall at the second sentence.

## This repository

watchworthy is the course project for the Agentic Engineering Workshop. Every lesson starts from a git tag. `git switch -c mywork greenfield` puts you here, with this story, made-up sample videos in `corpus/` (see `corpus/SOURCES.md`) and the feature requests in `BACKLOG.md`. Running the same command again resets you.
