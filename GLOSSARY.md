# Build This Next

Turns news stories into buildable project ideas and matches them to developers looking for something to build.

## Sourcing

**Article**:
A news story pulled from an external news feed. It is the raw material for Problem Spaces.
_Avoid_: news item, raw news, story

**Agent pipeline**:
The fixed sequence of LLM stages that turns one Article into one Problem Space.
_Avoid_: workflow, chain, processing

**Stage**:
One step of the Agent pipeline. It is performed by one agent and produces one section of a Problem Space.
_Avoid_: step, task

**Pipeline run**:
The record of one Agent pipeline execution over one Article, including every Stage's result and outcome.
_Avoid_: job, execution log

**User Submission**:
A problem described by hand by a person rather than drawn from an Article. Once it passes review, it becomes a Problem Space.
_Avoid_: user idea, custom problem

## Problem Spaces

**Problem Space**:
A real-world problem, framed as a project someone could build: what is wrong, who it affects, how valuable solving it is, and how long it would take.
_Avoid_: project, idea, problem, opportunity

**Problem field**:
The domain a Problem Space belongs to, with its industry tags and target users.
_Avoid_: category, industry

**Safety approval**:
The verdict on whether a Problem Space is fit to show to developers. Unapproved Problem Spaces are never offered.
_Avoid_: moderation, content filter

**Value scores**:
The ratings of a Problem Space for overall value, originality, social impact, market potential and business viability.
_Avoid_: quality, rating

**Solution type**:
A kind of thing that could solve the problem, such as a web app, mobile app or hardware device. It is a suggestion, never a constraint: a problem can be solved in any form.
_Avoid_: platform, project type (when describing a Problem Space)

**Duration estimate**:
The predicted effort to build a Problem Space, given as hours per Skill level, together with a complexity score.
_Avoid_: timeline, effort

**Claim**:
A developer taking a Problem Space for themselves. A claimed Problem Space is no longer offered to anyone.
_Avoid_: reserve, pick, select

## Matching

**Developer Profile**:
What a developer tells us about themselves to find a Problem Space: Skill level, time available, Goals, preferred project types and interests.
_Avoid_: preferences, user settings, project form

**Skill level**:
How experienced the developer is: amateur, novice or advanced.
_Avoid_: experience, seniority

**Goal**:
Why the developer wants to build something: a portfolio project, learning skills, a competition, solving a problem, or a side hustle. Each Goal favours different Value scores.
_Avoid_: purpose, intent

**Problem Space matching**:
Choosing and ranking the Problem Spaces that fit a Developer Profile.
_Avoid_: filtering, search, recommendation

**Goal fit**:
Whether a Problem Space's Value scores and complexity sit inside the bands that every selected Goal requires.
_Avoid_: goal filter, goal score

**Relevance**:
How closely a Problem Space's Problem field relates to the developer's interests and industry tags.
_Avoid_: similarity (outside embeddings), search match

**Relaxed match**:
A match result where no Problem Space passed every check, so only Safety approval and time are required.
_Avoid_: fallback, loose match

**Match score**:
How well one Problem Space fits one Developer Profile, used to order a match result. A Solution type the developer likes raises it, but never decides whether a Problem Space is offered.
_Avoid_: rank, rating
