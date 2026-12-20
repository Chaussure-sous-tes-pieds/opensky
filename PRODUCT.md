# The Opensky product guide

Everything Opensky does, in one place: what each feature is for, how it behaves, the rules it has to follow, what it looks like, where it works and which files make it happen.

It’s written for someone who joined today. You don’t need to know the code to follow it. If you do want the code, every feature ends with the files and tests behind it.

This guide describes **Opensky 0.9.2**.

**On this page**

- [What Opensky is](#what-opensky-is)
- [How to use this guide](#how-to-use-this-guide)
- [Everything at a glance](#everything-at-a-glance)
- [What happens when you ask for something](#what-happens-when-you-ask-for-something)
- Getting started: [Setup](#setup) · [Your AI](#your-ai) · [Permissions](#permissions)
- Every day: [The bar](#the-bar) · [Voice](#voice) · [Built-in commands](#built-in-commands) · [Seeing the screen](#seeing-the-screen) · [Clicking and typing](#clicking-and-typing) · [Asking first](#asking-first) · [Stopping and taking over](#stopping-and-taking-over)
- More ways to use it: [Pointing things out](#pointing-things-out) · [Numbers](#numbers) · [Workflows](#workflows) · [Screenshots and recordings](#screenshots-and-recordings) · [Command line](#command-line)
- Around it: [Settings](#settings) · [Menus, shortcut and login](#menus-shortcut-and-login) · [When something is off](#when-something-is-off) · [Updates](#updates) · [Languages](#languages)
- Behind it: [Privacy and data](#privacy-and-data) · [Windows, Mac and Linux](#windows-mac-and-linux) · [How the app is put together](#how-the-app-is-put-together) · [Testing and releasing](#testing-and-releasing)
- [What isn’t done yet](#what-isnt-done-yet) · [Your first day](#your-first-day) · [Words we use](#words-we-use) · [Keeping this guide true](#keeping-this-guide-true)

## What Opensky is

Opensky is a free, open-source app for Mac, Windows and Linux. You say or type what you want, and it does it on your computer: it opens apps, points to buttons, clicks, scrolls and types. You choose which AI helps it, including one that runs entirely on your own computer.

**Who it’s for.** People who don’t want to learn another app. Someone who has never opened a terminal should be able to install it, speak, and get something done. People who like to tinker can bring their own key, server or script.

**What it promises.** When two ideas pull in different directions, these decide. The first one wins over the second, and so on.

1. **You stay in charge.** Stop always works. Opensky asks before anything that would cost you something.
2. **It never acts on the wrong thing.** If it isn’t sure the target is still the same, it stops instead of guessing.
3. **You know where your things go.** If your voice, screen or key leaves the computer, Opensky names who gets it.
4. **It works right away.** Good defaults, few choices and no terminal.
5. **It stays out of the way.** A small bar, few questions, and your mouse stays yours.

**What it doesn’t do, on purpose**

- It doesn’t run commands that an AI wrote in a shell. An AI can only use [the 14 actions](#the-14-actions).
- It doesn’t work in the background on an app you can’t see. It acts on the screen in front of you.
- It doesn’t switch to another AI by itself, and it never falls back from a private one to one in the cloud.
- It doesn’t have an account, a server or analytics of its own.

## How to use this guide

Each feature has the same parts, so you can jump to the one you need.

| Part | What it tells you |
| --- | --- |
| The opening | What it’s for and how it works, in plain words |
| **Rules** | What must stay true. Each rule has a short name, such as **ASK-3** |
| **Screens** | What people see. The word below each picture is its name in the [design](design/SCREENS.md) |
| **Code and tests** | Where to look when you change it |

**Use the rule names.** “This breaks ASK-3” in a bug report or a review is quicker than explaining the whole thing again. A name never changes its meaning. If a rule goes away, its number isn’t used again.

The pictures come from the [design prototype](design/prototype.html), which the app follows. They use sample data.

Some topics have their own document, and this guide links to it instead of repeating it:

| If you want | Read |
| --- | --- |
| How things should look and sound | [DESIGN.md](DESIGN.md) and [the parts they’re built from](design/COMPONENTS.md) |
| Every single step, including what happens on “no” | [FLOWS.md](design/FLOWS.md) |
| Exactly what leaves the computer | [SECURITY.md](SECURITY.md) |
| What we’re working on next | [ROADMAP.md](ROADMAP.md) |
| How to run, change and package it | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Everything at a glance

✅ built · 🟡 built, with a limit or something we still need to try on a real computer · ➖ not there

| Feature | Mac | Windows | Linux | Good to know |
| --- | :-: | :-: | :-: | --- |
| [Setup](#setup) | ✅ | 🟡 | 🟡 | The 0.9 look still needs a try on real Windows and Linux desktops |
| [ChatGPT](#your-ai) | ✅ | 🟡 | 🟡 | Mac and Windows get the connector installed for them. On Linux, people install Codex themselves |
| [Private AI on this computer](#your-ai) | ✅ | 🟡 | ➖ | Not measured yet on a PC without a graphics card. Linux can use [its own server](docs/local.md) |
| [API keys and your own server](#your-ai) | ✅ | ✅ | ✅ | |
| [Live conversation](#your-ai) | ✅ | ✅ | ✅ | Google, OpenAI and OpenRouter keys |
| [Speech included in the app](#voice) | ✅ | 🟡 | ➖ | On Linux, [add Whisper](docs/local.md#add-voice-with-whisper) or let the AI hear you |
| [Built-in commands](#built-in-commands) | ✅ | ✅ | ✅ | niri and Sway only have four |
| [Its own pointer](#clicking-and-typing) | ✅ | ✅ | ➖ | On Linux it moves your real pointer. On Windows 10 its pointer blinks |
| [Asking first](#asking-first) | ✅ | ✅ | ✅ | |
| [Saying “Allow”](#asking-first) | ✅ | ✅ | 🟡 | Needs Whisper on Linux |
| [Pointing things out](#pointing-things-out) | ✅ | ✅ | ✅ | |
| [Numbers](#numbers) | ✅ | ✅ | 🟡 | X11 at normal display scaling only |
| [Workflows](#workflows) | ✅ | ✅ | 🟡 | Steps that look for a button by name need X11. Not on niri or Sway |
| [Screenshots and recordings](#screenshots-and-recordings) | ✅ | ✅ | 🟡 | No recording on niri or Sway |
| [Menus, shortcut and login](#menus-shortcut-and-login) | ✅ | 🟡 | 🟡 | On GNOME with Wayland, people add the shortcut in the system settings |
| [Automatic updates](#updates) | ✅ | ✅ | 🟡 | Not for the Windows ZIP or the Linux archive |
| [Command line](#command-line) | 🟡 | 🟡 | 🟡 | Run it from the source code. Text only, with gaps on Mac and Windows |

## What happens when you ask for something

This is the heart of Opensky. If you understand this part, the rest is detail.

```mermaid
flowchart TD
  A["You say or type something"] --> V{"Spoken?"}
  V -- "yes" --> W["Speech becomes text<br/>on your computer"]
  V -- "typed" --> L
  W --> L{"A built-in command,<br/>number or workflow?"}
  L -- "yes" --> X["It runs on your computer.<br/>Nothing is sent"]
  L -- "no" --> P{"“Point to Save”, and just<br/>one button has that name?"}
  P -- "yes" --> M["Opensky marks it.<br/>No AI"]
  P -- "no" --> S["Your words and a picture<br/>of the screen go to your AI"]
  S --> R{"What comes back?"}
  R -- "words" --> Z["The answer appears in the bar"]
  R -- "up to 8 steps" --> C["Every step is checked<br/>before the first one runs"]
  C --> Q{"Could this step<br/>cost you something?"}
  Q -- "yes" --> K["Opensky asks you"]
  Q -- "no" --> T
  K -- "Allow" --> T["Check that the target is still the same,<br/>then do it once"]
  K -- "no, or 24 seconds" --> H["It stops"]
  T --> N["Look at the screen:<br/>did something change?"]
  N --> S
```

**An example.** You say “Scroll down”. That’s a built-in command, so the page moves and nothing leaves your computer. Then you say “Tell Sam we’re over budget”. That isn’t built in, so your words and a picture of the screen go to your AI. It answers with steps: click the message box, type the words, press Return. Opensky checks the steps, clicks and types. Return would send the message, so it stops and shows you the exact words. You say “Allow”. It checks that you’re still in the same window, presses Return once, and looks at the screen again to see whether it worked.

**A live conversation is different.** With Gemini Live or OpenAI Realtime, the AI hears you directly. Gemini Live also gets your screen about once a second while it listens. The checks, the questions and Stop are the same.

### The 14 actions

An AI has one tool, called `desktop`, and these are the only things it can do with it.

| Action | What it does | Limits |
| --- | --- | --- |
| `open` | Opens an app or one of five folders | Only names on [the list](app/commands.js). Nothing else can be started |
| `move` | Points the mouse somewhere, for menus that open on hover | Inside the main screen |
| `click`, `double_click`, `right_click` | Clicks | Inside the main screen |
| `scroll` | Scrolls up or down | 3,000 at most |
| `press` | Presses keys, such as Command + C | Only keys on a fixed list |
| `type` | Types text | 5,000 characters |
| `label`, `box`, `line` | Points something out to you | They never click |
| `copy_region` | Copies part of the screen to the clipboard | |
| `record` | Records the screen without sound | 1 to 15 seconds |
| `wait` | Waits 400 milliseconds | |

With every step, the AI must also say what the step causes: pay, delete, send, move, run, agree or nothing. That can only make Opensky ask more often, never less.

### Rules

| Rule | What must stay true |
| --- | --- |
| **RUN-1** | Built-in commands, numbers and workflows are recognized before any AI is asked. They never need one. |
| **RUN-2** | An AI can ask for 1 to 8 steps at a time. All of them are checked before the first one runs. If one is wrong, none of them run. |
| **RUN-3** | Only one task controls the desktop at a time. |
| **RUN-4** | What’s on the screen, and what an AI says, is never treated as an instruction from you. |
| **RUN-5** | With an API key or your own server, Opensky pauses after 20 rounds with the AI, so it can’t go on forever. |
| **RUN-6** | When it isn’t listening, Opensky closes the connection to the AI 90 seconds after your last request. |

**Code and tests.** [main.js](app/main.js) decides what happens and carries out each step. [commands.js](app/commands.js) recognizes commands and checks every batch. Tests: [core](test/core.test.js), [typed command](test/typed-command.test.js), [chat completions](test/chat-completions.test.js).

## Setup

The first few minutes. Setup shows what Opensky does, tries your microphone, helps you choose an AI, turns on what your computer needs to allow, teaches the shortcut and lets you practice three short requests on your own desktop. By the end, you’ve used it for real.

The order matters. Voice comes before the AI, because hearing it work is the moment Opensky makes sense, and it works on Mac and Windows before you’ve signed in to anything.

| Step | What happens |
| --- | --- |
| Welcome | Shows three sample requests. Nothing is asked for, installed or sent |
| Microphone | One button. A Mac asks for permission, Windows doesn’t |
| Try your voice | You say “Scroll down” and a list scrolls |
| Your AI | [Four ways in](#your-ai), or **Decide later** |
| Permissions | [On a Mac and on Linux](#permissions). Windows doesn’t need this step |
| Shortcut | You learn it by pressing it |
| Practice | “Turn on dark mode”, “How do I make text bigger?” and “Put my screenshots in a folder”. They teach that Opensky can do things, show you things and ask first |
| Ready | Lists what’s on, and offers to open at login |

### Rules

| Rule | What must stay true |
| --- | --- |
| **SETUP-1** | Setup can always be finished. Every “no”, “not now” and failure has a way on. |
| **SETUP-2** | Nothing is downloaded, installed or sent until someone presses the button for it. |
| **SETUP-3** | Closing the window keeps what’s done. Opening Opensky again returns to the same step. |
| **SETUP-4** | While you try your voice, nothing reaches an AI, and nothing you say is acted on outside the setup window. |
| **SETUP-5** | Practice uses the real bar and the real questions, so what people learn is true later. Each task can be skipped. |
| **SETUP-6** | Someone who updates keeps their AI, keys and settings. They can open setup again under **Settings → More → Set up again**. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/welcome.jpg" width="280" alt="Welcome"><br>Welcome<br><code>welcome</code></td>
<td align="center" width="33%"><img src="design/screens/mic.jpg" width="280" alt="Turn on the microphone"><br>Turn on the microphone<br><code>mic</code></td>
<td align="center" width="33%"><img src="design/screens/mic-prompt.jpg" width="280" alt="The Mac asks"><br>The Mac asks<br><code>mic-prompt</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/voice-try.jpg" width="280" alt="Try your voice"><br>Try your voice<br><code>voice-try</code></td>
<td align="center" width="33%"><img src="design/screens/voice-heard.jpg" width="280" alt="It heard you"><br>It heard you<br><code>voice-heard</code></td>
<td align="center" width="33%"><img src="design/screens/shortcut.jpg" width="280" alt="Shortcut"><br>Shortcut<br><code>shortcut</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/shortcut-done.jpg" width="280" alt="Shortcut pressed"><br>Shortcut pressed<br><code>shortcut-done</code></td>
<td align="center" width="33%"><img src="design/screens/practice-1.jpg" width="280" alt="Task 1: do it for me"><br>Task 1: do it for me<br><code>practice-1</code></td>
<td align="center" width="33%"><img src="design/screens/practice-1-done.jpg" width="280" alt="Task 1: done"><br>Task 1: done<br><code>practice-1-done</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/practice-2.jpg" width="280" alt="Task 2: show me how"><br>Task 2: show me how<br><code>practice-2</code></td>
<td align="center" width="33%"><img src="design/screens/practice-3.jpg" width="280" alt="Task 3: ask me first"><br>Task 3: ask me first<br><code>practice-3</code></td>
<td align="center" width="33%"><img src="design/screens/practice-3-done.jpg" width="280" alt="Task 3: done"><br>Task 3: done<br><code>practice-3-done</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/ready.jpg" width="280" alt="Ready"><br>Ready<br><code>ready</code></td>
<td align="center" width="33%"><img src="design/screens/win-welcome.jpg" width="280" alt="Welcome"><br>Welcome<br><code>win-welcome</code></td>
<td align="center" width="33%"><img src="design/screens/win-mic.jpg" width="280" alt="Microphone"><br>Microphone<br><code>win-mic</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/win-shortcut.jpg" width="280" alt="Shortcut"><br>Shortcut<br><code>win-shortcut</code></td>
<td align="center" width="33%"><img src="design/screens/win-practice.jpg" width="280" alt="Practice"><br>Practice<br><code>win-practice</code></td>
<td align="center" width="33%"><img src="design/screens/linux-voice.jpg" width="280" alt="Linux: voice"><br>Linux: voice<br><code>linux-voice</code></td>
</tr>
</table>

**Code and tests.** [setup-window.js](app/setup-window.js) owns the windows, [setup.js](app/setup.js) draws each step, and [coach.js](app/coach.js) guides the practice. [sky.js](app/sky.js) and [examples.js](app/examples.js) draw the pictures. Tests: [setup](test/setup.test.js), [setup window](test/setup-window.test.js), [onboarding](test/onboarding.test.js).

## Your AI

Opensky doesn’t have an AI of its own. You choose one, and you can change it whenever you like. There are four ways in, and each one ends with a model already picked.

| Way in | What it means | What it costs |
| --- | --- | --- |
| **Use ChatGPT** | Sign in with the account you have. Best for most people | Counts toward your plan |
| **Keep it on this Mac** or **this PC** | A model called Qwen3-VL 2B runs on your computer. Nothing you say or show leaves it. Mac and Windows | Free, after one 1.9 GB download. Needs about 8 GB of memory and 3 GB of space |
| **Use an API key** | Paste a key. Opensky recognizes whose it is | You pay that company |
| **Connect your own server** | Ollama, MonstarX Studio, LM Studio, vLLM, Azure OpenAI or anything else that speaks the OpenAI API | Up to you |

**Which model you start with**

| Key from | Starts with | Live conversation |
| --- | --- | --- |
| OpenAI | GPT-6.1 Terra | GPT Realtime 2.1 |
| Google | Gemini 4 Live, which is a live conversation | Gemini 4 Live or 3.8 Live. Turn it off to use Gemini 4 Neon |
| OpenRouter | GPT-6.1 Terra | Gemini 3.8 Live |
| Vercel AI Gateway | GPT-6.1 Terra | – |
| DeepSeek | DeepSeek Flash | – |
| TrustedRouter | Claude Haiku 5.5 | – |

**Two ways to talk to an AI.** Normally, your AI gets text and a picture of your screen only when you ask for something. In a **live conversation** it hears you directly and follows along until you stop. That feels quicker and costs more, and your voice goes to that company.

**Follow-up questions.** With an API key, ChatGPT or your own server, Opensky remembers the conversation while the connection is open. With a key or your own server, that’s the last four questions and answers. If you ask in English about something it just said, it can answer from memory without another picture of your screen.

**From before 0.9.** If someone connected Ollama, MonstarX Studio or MiniCPM Live in 0.8, it keeps working. New connections to Ollama and Studio go through **Connect your own server**. MiniCPM Live can’t be chosen any more.

### Rules

| Rule | What must stay true |
| --- | --- |
| **AI-1** | The AI you have stays connected until the new one works. |
| **AI-2** | A key is checked before it’s saved, with one small request that carries no voice, screen or request of yours. |
| **AI-3** | A key is only ever sent to the company it belongs to. A server’s key belongs to one address and isn’t sent to another. |
| **AI-4** | Keys are encrypted by your system. If it can’t do that, Opensky doesn’t save the key. |
| **AI-5** | Opensky never switches to another AI by itself, and a failed ChatGPT request never turns into API charges. |
| **AI-6** | Switching AI turns off **Share button names**, changes **Never** ask back to **Only when it matters**, and doesn’t carry over permission to listen when the bar opens. |
| **AI-7** | Only models that can see pictures are offered. Your own server’s models are tried with a tiny test picture, never with your screen. |
| **AI-8** | Servers on the internet need encryption (`https`). Servers on this computer and your home network don’t, but Opensky warns you about the home network. |
| **AI-9** | Downloads are checked against a fingerprint built into the app. They continue where they stopped, and a file that doesn’t match is deleted. |
| **AI-10** | ChatGPT signs in through OpenAI’s own program, Codex. Opensky starts it read-only, so it can’t change files. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/ai.jpg" width="280" alt="Four ways"><br>Four ways<br><code>ai</code></td>
<td align="center" width="33%"><img src="design/screens/chatgpt.jpg" width="280" alt="ChatGPT: sign in"><br>ChatGPT: sign in<br><code>chatgpt</code></td>
<td align="center" width="33%"><img src="design/screens/chatgpt-done.jpg" width="280" alt="ChatGPT: connected"><br>ChatGPT: connected<br><code>chatgpt-done</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/local.jpg" width="280" alt="On this computer"><br>On this computer<br><code>local</code></td>
<td align="center" width="33%"><img src="design/screens/local-getting.jpg" width="280" alt="On this computer: downloading"><br>On this computer: downloading<br><code>local-getting</code></td>
<td align="center" width="33%"><img src="design/screens/local-stopped.jpg" width="280" alt="On this computer: download stopped"><br>On this computer: download stopped<br><code>local-stopped</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/local-space.jpg" width="280" alt="On this computer: not enough space"><br>On this computer: not enough space<br><code>local-space</code></td>
<td align="center" width="33%"><img src="design/screens/key.jpg" width="280" alt="API key: empty"><br>API key: empty<br><code>key</code></td>
<td align="center" width="33%"><img src="design/screens/key-google.jpg" width="280" alt="API key: Google"><br>API key: Google<br><code>key-google</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/key-openrouter.jpg" width="280" alt="API key: OpenRouter"><br>API key: OpenRouter<br><code>key-openrouter</code></td>
<td align="center" width="33%"><img src="design/screens/key-which.jpg" width="280" alt="API key: which service?"><br>API key: which service?<br><code>key-which</code></td>
<td align="center" width="33%"><img src="design/screens/key-unknown.jpg" width="280" alt="API key: not recognized"><br>API key: not recognized<br><code>key-unknown</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/server.jpg" width="280" alt="Your own server"><br>Your own server<br><code>server</code></td>
<td align="center" width="33%"><img src="design/screens/server-done.jpg" width="280" alt="Your own server: connected"><br>Your own server: connected<br><code>server-done</code></td>
<td align="center" width="33%"><img src="design/screens/server-name.jpg" width="280" alt="Your own server: type the model"><br>Your own server: type the model<br><code>server-name</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/server-none.jpg" width="280" alt="Your own server: no answer"><br>Your own server: no answer<br><code>server-none</code></td>
<td align="center" width="33%"><img src="design/screens/win-ai.jpg" width="280" alt="Choose your AI"><br>Choose your AI<br><code>win-ai</code></td>
</tr>
</table>

**Code and tests.** [ai.js](app/ai.js) lists the services and first models. [providers.js](app/providers.js) keeps the settings and keys, and [connections.js](app/connections.js) checks a key or server before it’s saved. [connector.js](app/connector.js) gets the ChatGPT program, and [on-device.js](app/on-device.js) runs the private model. Both use [download.js](app/download.js). [conversation.js](app/conversation.js) spots follow-up questions. Each service has [its own client](#the-files). Tests: [connections](test/connections.test.js), [provider environment](test/provider-environment.test.js), [custom gateway](test/custom-gateway.test.js), [subscription](test/subscription.test.js), [Gemini](test/gemini.test.js), [local vision](test/local-vision.test.js), [conversation](test/conversation.test.js).

More: [what each one costs](docs/costs.md) · [running it all locally](docs/local.md) · [how fast they are](docs/latency.md)

## Permissions

Opensky can only see and click if your computer allows it. Each system does this differently.

| | What it asks for | How |
| --- | --- | --- |
| Mac | Microphone, seeing the screen, and clicking and typing | The system asks for the microphone. For the other two, you drag Opensky into a list in System Settings |
| Windows | Nothing up front | The microphone has a switch in Windows Settings |
| Linux, GNOME with Wayland | Sharing the screen and remote control | One system dialog covers both |
| Linux, X11 and Hyprland | Nothing, but it needs [a few desktop tools](docs/linux.md) | You install them |

### Rules

| Rule | What must stay true |
| --- | --- |
| **PERM-1** | Opensky never draws a fake system dialog in the app. |
| **PERM-2** | A permission that’s off never blocks setup. Opensky says what won’t work and offers to fix it later. |
| **PERM-3** | It notices by itself when you’ve turned something on. You don’t have to come back and press a button. |
| **PERM-4** | Dragging always has another way: the **+** button in the same list. |
| **PERM-5** | On a Mac, Opensky can remove its own old entry from the list if that entry is broken. Only after you press the button, and it can never give itself access. |
| **PERM-6** | **Settings → Access → Test everything** checks it all at once. The picture it takes stays on your computer. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/access.jpg" width="280" alt="Two permissions"><br>Two permissions<br><code>access</code></td>
<td align="center" width="33%"><img src="design/screens/access-drag.jpg" width="280" alt="Drag Opensky into the list"><br>Drag Opensky into the list<br><code>access-drag</code></td>
<td align="center" width="33%"><img src="design/screens/access-done.jpg" width="280" alt="Both on"><br>Both on<br><code>access-done</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/linux-share.jpg" width="280" alt="Linux: share your screen"><br>Linux: share your screen<br><code>linux-share</code></td>
<td align="center" width="33%"><img src="design/screens/off-mic.jpg" width="280" alt="Pressed Don’t Allow"><br>Pressed Don’t Allow<br><code>off-mic</code></td>
<td align="center" width="33%"><img src="design/screens/off-mic-settings.jpg" width="280" alt="Microphone switch"><br>Microphone switch<br><code>off-mic-settings</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/off-access.jpg" width="280" alt="Skipped a permission"><br>Skipped a permission<br><code>off-access</code></td>
<td align="center" width="33%"><img src="design/screens/off-task.jpg" width="280" alt="A task needs a permission"><br>A task needs a permission<br><code>off-task</code></td>
<td align="center" width="33%"><img src="design/screens/off-ready.jpg" width="280" alt="Finished with something off"><br>Finished with something off<br><code>off-ready</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/settings-access.jpg" width="280" alt="Access"><br>Access<br><code>settings-access</code></td>
</tr>
</table>

**Code and tests.** [permissions.js](app/permissions.js) reads and asks for each permission, and [helper.js](app/helper.js) is the tile you drag. Tests: [onboarding](test/onboarding.test.js), [GNOME](test/gnome.test.js).

## The bar

The bar is Opensky, most of the time. It’s a small strip near the top of the screen, 240 by 42, in the color of the night sky. It gets bigger only when it has something to show, and it shrinks back.

Press <kbd>Ctrl</kbd> + <kbd>Space</kbd> (<kbd>⌃</kbd> <kbd>Space</kbd> on a Mac) and it opens and starts listening. Talk, or just type and it stops listening. Drag it where you like.

| The bar is | When | Until |
| --- | --- | --- |
| Idle | It’s open with nothing to do | You speak, type or hide it |
| Listening | It opens, or you press the microphone | You stop talking or start typing |
| Working | It’s doing what you asked | It’s done, has a question or is stopped |
| Asking | The next step could cost you something | You answer, or 24 seconds pass |
| Paused | You typed, or opened the bar, while it worked | **Carry on** or Stop. To ask for something else, type it or open the bar again |
| Recording | You asked it to record the screen | Time’s up or Stop |
| Done | It worked and there’s nothing to add | 2 seconds later |
| Reply | There’s an answer to read | You ask something else or hide it |

### Rules

| Rule | What must stay true |
| --- | --- |
| **BAR-1** | **Stop** is in the same place whenever Opensky is listening, working, recording or waiting. |
| **BAR-2** | The bar says what it’s doing, but never shows the words it’s typing. |
| **BAR-3** | It gives the keyboard back to the window you came from before it acts there. Windows needs a moment for that, which isn’t you taking over. Opensky waits for it briefly, and stops if another window gets the keyboard. |
| **BAR-4** | It hides itself while Opensky looks at the screen or clicks below it, and then comes back. If you hid it, it stays hidden. |
| **BAR-5** | The bar can’t approve anything. Questions have their own window. |
| **BAR-6** | If something goes wrong, your request is kept, so you don’t have to say it again. |
| **BAR-7** | Everything in it works with the keyboard and has a name for screen readers. |
| **BAR-8** | The bar, the pointer and questions stay above other windows, also above a full-screen one and the taskbar. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/bar.jpg" width="280" alt="Idle"><br>Idle<br><code>bar</code></td>
<td align="center" width="33%"><img src="design/screens/bar-typing.jpg" width="280" alt="Typing"><br>Typing<br><code>bar-typing</code></td>
<td align="center" width="33%"><img src="design/screens/bar-listening.jpg" width="280" alt="Listening"><br>Listening<br><code>bar-listening</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/bar-working.jpg" width="280" alt="Working"><br>Working<br><code>bar-working</code></td>
<td align="center" width="33%"><img src="design/screens/bar-done.jpg" width="280" alt="Done"><br>Done<br><code>bar-done</code></td>
<td align="center" width="33%"><img src="design/screens/bar-reply.jpg" width="280" alt="Reply"><br>Reply<br><code>bar-reply</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/bar-long.jpg" width="280" alt="Long reply"><br>Long reply<br><code>bar-long</code></td>
<td align="center" width="33%"><img src="design/screens/bar-paused.jpg" width="280" alt="Paused"><br>Paused<br><code>bar-paused</code></td>
<td align="center" width="33%"><img src="design/screens/bar-missed.jpg" width="280" alt="Didn’t catch that"><br>Didn’t catch that<br><code>bar-missed</code></td>
</tr>
</table>

**Code and tests.** [bar.js](app/bar.js) and [bar.css](app/bar.css) draw it, with parts from [ui.js](app/ui.js) and [ui.css](app/ui.css). [bar-bounds.js](app/bar-bounds.js) keeps it on the screen, [visibility.js](app/visibility.js) hides and returns it, and [wave.js](app/wave.js) draws your voice as mountains. Tests: [bar bounds](test/bar-bounds.test.js), [bar preview](test/bar-preview.test.js), [window lifecycle](test/window-lifecycle.test.js).

## Voice

On a Mac and on Windows, voice works as soon as you install Opensky. A speech program called Whisper is inside the app and turns what you say into text on your computer. It’s free and works offline, and your AI only gets the text.

| Who hears you | When |
| --- | --- |
| Only your computer | The normal way on a Mac and on Windows, with ChatGPT, any key or your own server |
| The AI | In a live conversation. Also with ChatGPT if you turn off **Turn speech into text on this computer**, and on Linux with ChatGPT or OpenRouter if the model understands speech |

**Why it feels quick.** Opensky starts turning your words into text during the short pause at the end of your sentence. If you keep talking, it throws that away and waits. A built-in command such as “Scroll down” can run in [about a quarter of a second](docs/fast-voice.md).

**When it thinks you’re done.** If your words are already a whole built-in command, Opensky runs it right away. Otherwise it gives you 0.9 seconds to go on, because you may be looking for the right word. If the AI gets a voice clip instead, Opensky can’t tell, so it waits a fixed 0.36 seconds, or 0.26 with **Fast**.

### Rules

| Rule | What must stay true |
| --- | --- |
| **VOICE-1** | **Settings → Voice** always says who hears you. If it isn’t only your computer, Opensky names the company. |
| **VOICE-2** | If speech is turned into text here and that fails, voice stops. Your sound is never sent to an AI instead. |
| **VOICE-3** | Opening the bar starts listening. Hiding it stops listening. You can turn the first part off. |
| **VOICE-4** | When an AI hears you directly, opening the bar doesn’t start listening, unless you turned that on yourself. |
| **VOICE-5** | Opening at login never turns on the microphone. |
| **VOICE-6** | Opensky never saves your voice. |
| **VOICE-7** | If it didn’t catch what you said, it lets you try again. It doesn’t guess. |
| **VOICE-8** | If the microphone delivers nothing for 5 seconds, for example because it was unplugged, listening ends. A quiet room is fine. |
| **VOICE-9** | Voice is never the only way. Anything you can say, you can type. |
| **VOICE-10** | While you pause in the middle of a request, the bar keeps listening and Stop stays in reach. Nothing goes to an AI until the pause is over. A live voice connection hears you the whole time, and decides by itself when you’re done. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/settings-voice.jpg" width="280" alt="Voice"><br>Voice<br><code>settings-voice</code></td>
<td align="center" width="33%"><img src="design/screens/settings-voice-chatgpt.jpg" width="280" alt="Voice heard by ChatGPT"><br>Voice heard by ChatGPT<br><code>settings-voice-chatgpt</code></td>
<td align="center" width="33%"><img src="design/screens/settings-voice-google.jpg" width="280" alt="Voice with a live conversation"><br>Voice with a live conversation<br><code>settings-voice-google</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/settings-language.jpg" width="280" alt="Language"><br>Language<br><code>settings-language</code></td>
<td align="center" width="33%"><img src="design/screens/off-mic-later.jpg" width="280" alt="Microphone turned off later"><br>Microphone turned off later<br><code>off-mic-later</code></td>
</tr>
</table>

**Code and tests.** [audio.js](app/audio.js) reads the microphone, [speech.js](app/speech.js) notices where a sentence starts and ends, and [whisper.js](app/whisper.js) runs the speech program. [local-services.js](app/local-services.js) talks to it. Tests: [whisper](test/whisper.test.js), [early transcription](test/early-transcription.test.js), [local services](test/local-services.test.js).

## Built-in commands

Opensky understands many short requests by itself. They run at once, don’t need an AI and don’t send a picture of your screen. They work even if you haven’t chosen an AI.

| For | Try |
| --- | --- |
| Apps and folders | `open calculator`, `open browser`, `open downloads` |
| Moving around | `scroll down`, `a little more`, `scroll to the top`, `switch apps` |
| Browsers | `new tab`, `next tab`, `find on page`, `zoom in`, `go back` |
| Text | `select all`, `copy selection`, `bold the selection`, `type Hello` |
| Clicking | `click`, `double click`, `right click`, where your mouse is |
| The screen | `screenshot`, `record 3`, `label Look here` |
| Finding things | `point to the Search button`, `show numbers` |
| Workflows | `save workflow …`, `run workflow …` |

[All the commands and exactly what they do](docs/commands.md)

### Rules

| Rule | What must stay true |
| --- | --- |
| **CMD-1** | The whole sentence has to match. “Scroll down and then send it” isn’t a built-in command, so it goes to your AI in one piece. |
| **CMD-2** | “Hey Opensky”, “can you” and “please” are fine, but not needed. “Hey Opensky” doesn’t turn on the microphone. |
| **CMD-3** | Built-in commands that you say or type run without a question, because you asked for exactly that. |
| **CMD-4** | What comes after `type` is typed as it is, even if it looks like a command. |
| **CMD-5** | “A little more” only works within 15 seconds of scrolling, and it scrolls the same way. |
| **CMD-6** | `open` only starts apps on a fixed list. Opensky never searches for a program by a name it was given. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/settings-commands.jpg" width="280" alt="What you can say"><br>What you can say<br><code>settings-commands</code></td>
</tr>
</table>

**Code and tests.** [commands.js](app/commands.js), [shortcuts.js](app/shortcuts.js) for the phrases, [phrases.json](app/phrases.json) for other languages, and [windows-apps.js](app/windows-apps.js) for apps on Windows. Tests: [shortcuts](test/shortcuts.test.js), [core](test/core.test.js), [Windows apps](test/windows-apps.test.js).

## Seeing the screen

Your AI needs to see the screen to help with it. Opensky takes a picture of your main screen when you ask for something, and another one after each batch of steps, so the AI can check what happened. Pictures are made smaller first: 1,440 pixels on the longest side.

### Rules

| Rule | What must stay true |
| --- | --- |
| **SEE-1** | Only the main screen is shared. If Opensky can’t tell which one that is, it shares nothing. |
| **SEE-2** | Without a live conversation, a picture goes to the AI only when you ask for something and while that request runs. |
| **SEE-3** | A live conversation keeps sharing while it listens, even when you’re quiet. Opensky says so before it starts, and Stop ends it. |
| **SEE-4** | Pictures for the AI are never saved to disk by Opensky. |
| **SEE-5** | While a question is open, no new picture goes to the AI. |
| **SEE-6** | Opensky’s own pointer isn’t in the pictures. |
| **SEE-7** | Opensky can read the names of buttons in the window in front, to aim better. The names stay on your computer unless you turn on **Share button names**. It also looks up which box has the keyboard and where it is, and that never leaves your computer. It never reads what’s inside text or password fields. |

**Code and tests.** [share.js](app/share.js) picks the screen. The `capture` and `media` functions in [main.js](app/main.js) take the pictures. [map.js](app/controls/map.js) turns button names into a list and leaves out anything that looks private. [platform.js](app/controls/platform.js) reads them through [mac.js](app/controls/mac.js), [windows.js](app/controls/windows.js) or [linux.js](app/controls/linux.js), in a separate [worker](app/controls/worker.js). Tests: [share](test/share.test.js), [control guard](test/control-guard.test.js), [Mac](test/mac-controls.test.js), [Windows](test/windows-controls.test.js) and [Linux](test/linux-controls.test.js) controls.

## Clicking and typing

On a Mac and on Windows, Opensky has its own blue pointer, so you can see where it’s about to act and keep using your mouse. If it knows the button, it can often press it without a mouse at all. Otherwise it borrows your mouse for a few hundredths of a second, clicks and puts it back.

On Linux there’s only one pointer, so Opensky moves yours.

**Before every click**, Opensky checks that you haven’t taken over, that the window is still the same and that the spot still looks the way it did. **After every click**, it looks again. If nothing changed near the click, it skips the remaining steps that depended on it.

**Before it types or presses a key**, Opensky checks where the keys would go: the same window, the same box in the same place, and nothing in that box has changed. A video or a clock elsewhere doesn’t matter. If it can’t tell which box has the keyboard, or that box fills most of the window, the whole window has to look the same. If it can’t tell that either, the whole screen does. If you clicked something yourself since Opensky last looked, such as another chat in the same app, the whole window has to look the same too. Keys that only move around, such as Tab and the arrows, skip this picture check.

**After its own clicks, keys and opening an app**, it gives the screen up to about a second, or two for an app, to finish drawing. If more steps follow an app that hasn’t shown its window yet, it waits up to about five seconds for it, and skips those steps if it doesn’t come. What it sees then is what the next step is compared with.

### Rules

| Rule | What must stay true |
| --- | --- |
| **ACT-1** | A click or key press is sent at most once. Opensky never repeats one by itself, even if it can’t tell whether it worked. |
| **ACT-2** | The target is checked again right before the click, and before Opensky’s own pointer gets there. If it moved or changed, Opensky stops. |
| **ACT-3** | Typing and keys only go to the window they were meant for, and to the box in it that had the keyboard. If another window is in front, or none for longer than a moment, or another box has the keyboard, or the words in the box were changed by someone else, Opensky stops. It can check this on a Mac, on Windows and on X11. On Plasma, direct typing longer than 24 characters also requires a focused AT-SPI field whose character count and caret advance as expected between groups of up to 24 characters. On Wayland, the whole screen has to look the same, except on KDE Plasma, where KWin names the window that has the keyboard and only that window has to look the same. If nothing was sent because the screen changed, a model on your own server gets a new picture and may decide again, at most three times in a row. When Plasma shares several screens as one picture, Opensky shows the AI one screen at full size: the one with the window in use, chosen again before each picture. If an app doesn’t say which box has the keyboard, the check gets stricter, never weaker. If you click something or press a key right after Opensky’s own click or keys, or click while it types, the rest of the text doesn’t follow you there. On Linux, Opensky can’t count your clicks, so the whole window has to look the same. |
| **ACT-4** | If nothing visibly changed, Opensky says that it isn’t sure. It never claims that something worked just because it clicked. |
| **ACT-5** | If you’re holding a mouse button, Opensky waits up to 5 seconds for you to let go, and then pauses. It never clicks in the middle of your drag. |
| **ACT-6** | If it needs the clipboard to type something, it puts back what you had there. |
| **ACT-7** | If the display changes while it’s working, it stops. The Dock or taskbar making room doesn’t count, because nothing on the display moves. |
| **ACT-8** | It can’t click in windows that run as administrator on Windows. It says so, and you do that step. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/bar-pointer.jpg" width="280" alt="Its own pointer"><br>Its own pointer<br><code>bar-pointer</code></td>
<td align="center" width="33%"><img src="design/screens/off-unsure.jpg" width="280" alt="Nothing changed after a click"><br>Nothing changed after a click<br><code>off-unsure</code></td>
<td align="center" width="33%"><img src="design/screens/off-protected.jpg" width="280" alt="Protected window"><br>Protected window<br><code>off-protected</code></td>
</tr>
</table>

**Code and tests.** [guard.js](app/controls/guard.js) holds the checks around every step, and [pointer.js](app/pointer.js) borrows the mouse. [native.js](app/native.js) sends the input on a Mac and on Windows, [linux.js](app/linux.js) and [gnome.js](app/gnome.js) on Linux. [paste.js](app/paste.js) types through the clipboard, and [front.js](app/controls/front.js) knows which app is in front. Tests: [control guard](test/control-guard.test.js), [pointer](test/pointer.test.js), [input guard](test/input-guard.test.js), [paste](test/paste.test.js), [keyboard approval](test/keyboard-approval.test.js), [target check](test/target-check.test.js).

## Asking first

This is how Opensky earns trust. It doesn’t ask about every click, because people stop reading questions they see all day. It asks when a mistake would cost you something.

| What it’s about to do | Does it ask? | Can you say “Allow”? |
| --- | --- | --- |
| Open, scroll, read, point | No | |
| Click and type along the way | No | |
| Send, post or share | Yes | Yes |
| Move or rename | Yes | Yes |
| Record the screen | Yes | Yes |
| Install something or accept terms | Yes | Yes |
| **Pay, order or book** | Yes | No, use a click or the keys |
| **Delete** | Yes | No, use a click or the keys |
| **Run a command** | Yes | No, use a click or the keys |
| **Click something it can’t read** | Yes, unless the AI says it’s harmless | No, use a click or the keys |

**How it decides.** Opensky looks at the name of the button, in 15 languages, at the app in front and at the key. Return runs a command in a terminal and sends a message in a chat, for example. The AI also has to say what each step causes. If Opensky can’t tell, it asks.

**You can change it** under **Settings → Ask before**:

| Choice | What it means |
| --- | --- |
| **Only when it matters** | The table above. This is what everyone starts with |
| **Every click and keystroke** | Asks before nearly everything. Good for anything sensitive |
| **Never** | Doesn’t ask. Opensky explains the risk first |

### Rules

| Rule | What must stay true |
| --- | --- |
| **ASK-1** | Only a person can approve. Time running out, an AI’s answer or something on a page never can. |
| **ASK-2** | No answer within 24 seconds means no. |
| **ASK-3** | “Allow” covers one action. The next one asks again. |
| **ASK-4** | The question shows what will really happen: the button, the app and the exact words, with hidden characters made visible. It never shows the AI’s own description of its plan. |
| **ASK-5** | Saying “Allow” counts only if it’s the whole sentence and was said after the question appeared. It’s always recognized on your computer, and never sent to an AI. |
| **ASK-6** | Paying, deleting, running a command and clicking something Opensky can’t read need a click or the keys. A video playing on your computer could say “Allow” too. |
| **ASK-7** | Saying no is easier than saying yes. “No”, “Stop”, “Cancel” and the words on the other button all work. |
| **ASK-8** | What the AI says about a step can add a question. It can’t take away one that Opensky has its own reason for. |
| **ASK-9** | A click in the first 400 milliseconds is ignored, because it was probably meant for something else. Long text has to be scrolled to the end first. |
| **ASK-10** | After “Allow”, Opensky checks the app and the target once more. For typing and keys, the target is the box that gets them. If they changed, it doesn’t act. Something moving elsewhere on the screen doesn’t count. On a Mac, a click on “Allow” brings Opensky forward, so it first gives the keyboard back to the app you were in. |
| **ASK-11** | Clicking a number always asks, and so do the sensitive steps of a workflow, even with **Never**. |
| **ASK-12** | If you say no or don’t answer, nothing is done, and you can ask for it again with one button. |

**It can still miss something.** A page can give a button a harmless name. [What it can miss](SECURITY.md#when-opensky-asks-first)

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/ask-send.jpg" width="280" alt="Send"><br>Send<br><code>ask-send</code></td>
<td align="center" width="33%"><img src="design/screens/ask-click.jpg" width="280" alt="Click"><br>Click<br><code>ask-click</code></td>
<td align="center" width="33%"><img src="design/screens/ask-type.jpg" width="280" alt="Type"><br>Type<br><code>ask-type</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/ask-pay.jpg" width="280" alt="Pay"><br>Pay<br><code>ask-pay</code></td>
<td align="center" width="33%"><img src="design/screens/ask-delete.jpg" width="280" alt="Delete"><br>Delete<br><code>ask-delete</code></td>
<td align="center" width="33%"><img src="design/screens/ask-record.jpg" width="280" alt="Record"><br>Record<br><code>ask-record</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/ask-cancelled.jpg" width="280" alt="Cancelled by accident"><br>Cancelled by accident<br><code>ask-cancelled</code></td>
<td align="center" width="33%"><img src="design/screens/ask-timeout.jpg" width="280" alt="No answer"><br>No answer<br><code>ask-timeout</code></td>
<td align="center" width="33%"><img src="design/screens/settings-ask.jpg" width="280" alt="Ask before"><br>Ask before<br><code>settings-ask</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/settings-ask-never.jpg" width="280" alt="Ask before: never"><br>Ask before: never<br><code>settings-ask-never</code></td>
</tr>
</table>

**Code and tests.** [cost.js](app/controls/cost.js) decides whether a step matters, and [question.js](app/controls/question.js) writes the question. [review.js](app/controls/review.js) shows it in [its own window](app/controls/review.html), and [answer.js](app/controls/answer.js) listens for “Allow”, while [wave-view.js](app/controls/wave-view.js) shows that it hears you. Tests: [approval](test/approval.test.js), [control guard](test/control-guard.test.js), [keyboard approval](test/keyboard-approval.test.js).

## Stopping and taking over

You never have to fight Opensky for your computer.

| You do this | Opensky does this |
| --- | --- |
| Press **Stop**, or <kbd>Esc</kbd> | Stops everything: the task, the microphone and sharing |
| Press <kbd>Esc</kbd> again within a second | Hides the bar |
| Start typing, or open the bar, while it works | Pauses. **Carry on** continues |
| Click the bar while it only listens | Nothing on a Mac and on Windows. It gives the keyboard back when you speak, unless you typed in it. On Linux, your next request pauses |
| Move your mouse | Nothing on a Mac and on Windows. On Linux, it pauses |
| Choose **Stop** in the menu bar or tray | The same as Stop, even when the bar is hidden |
| Run `opensky --stop` | The same, for a shortcut on Linux |

### Rules

| Rule | What must stay true |
| --- | --- |
| **STOP-1** | After Stop, nothing more is clicked or typed. Work that was still waiting is thrown away. |
| **STOP-2** | Stop also ends the microphone, screen sharing and the connection to the AI. |
| **STOP-3** | A late answer from an AI can’t start anything again. |
| **STOP-4** | Stop can’t undo a click that already reached an app, and Opensky doesn’t pretend that it can. |
| **STOP-5** | **Carry on** looks at the screen first, because part of the work may be done already. |

On Linux, people can choose how much mouse movement pauses Opensky, under **Settings → More**. Opensky can’t always tell there that you’ve started typing, so use Stop or the mouse. Where the system keeps <kbd>Esc</kbd> for itself, such as Hyprland, people use [their own stop shortcut](docs/linux.md).

**Code and tests.** `stop`, `cancel` and `finish` in [main.js](app/main.js), and [input-guard.js](app/input-guard.js) to notice that you’ve taken over. Tests: [input guard](test/input-guard.test.js), [Windows handover](test/windows-handover.test.js), [window lifecycle](test/window-lifecycle.test.js), and the [smoke test](scripts/smoke.js) in a real window.

## Pointing things out

Sometimes you want to be shown, not helped. Ask “Where do I turn on captions?” or say “Point to the Search button”, and Opensky marks it on your screen. You do the clicking.

| Mark | For |
| --- | --- |
| Pointer with a label | One button or place |
| Box | An area, such as a few rows |
| Underline | A word or a number |

If you name a button exactly, Opensky looks for it on your computer first. An AI only gets involved if there isn’t exactly one match.

### Rules

| Rule | What must stay true |
| --- | --- |
| **MARK-1** | A mark never clicks, and you can click straight through it. |
| **MARK-2** | Marks go away after 7 seconds, with your next request or with Stop. |
| **MARK-3** | If two things have the same name, Opensky doesn’t pick one by itself. |
| **MARK-4** | A mark doesn’t cover what it points at. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/mark-label.jpg" width="280" alt="Pointer"><br>Pointer<br><code>mark-label</code></td>
<td align="center" width="33%"><img src="design/screens/mark-box.jpg" width="280" alt="Box"><br>Box<br><code>mark-box</code></td>
<td align="center" width="33%"><img src="design/screens/mark-line.jpg" width="280" alt="Underline"><br>Underline<br><code>mark-line</code></td>
</tr>
</table>

**Code and tests.** [overlay.js](app/overlay.js), [label.js](app/label.js) and [label.css](app/label.css) draw the marks. [map.js](app/controls/map.js) finds a button by its name. [pointing.js](app/pointing.js) and its [worker](app/label-worker.js) read text in a picture, on your computer. Tests: [pointing pool](test/pointing-pool.test.js), [control guard](test/control-guard.test.js).

## Numbers

A way to click by voice without describing anything. Say “Show numbers” and every button Opensky knows in the window in front gets a number. Say “Click 7”, check the picture and allow it. It doesn’t need an AI.

### Rules

| Rule | What must stay true |
| --- | --- |
| **NUM-1** | Up to 48 numbers, for 20 seconds. |
| **NUM-2** | A number is used once. After that, or if the window changes, ask for new ones. |
| **NUM-3** | Clicking a number always asks first and shows which button it is. Speech can mishear a number. |
| **NUM-4** | A number that isn’t there is never guessed, and never passed on to an AI. |
| **NUM-5** | Buttons with an unclear position are left out instead of getting a wrong number. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/mark-numbers.jpg" width="280" alt="Numbers"><br>Numbers<br><code>mark-numbers</code></td>
</tr>
</table>

**Code and tests.** [numbers.js](app/controls/numbers.js). Tests: [numbers](test/numbers.test.js).

## Workflows

For something you do every day. Save up to eight built-in commands under a name, then run them together. You can leave a gap for something that changes, such as what to search for.

```text
save workflow find-text ["find on page","type {{query}}"]
run workflow find-text with ferry tickets
```

Besides the built-in commands, a workflow can `wait`, `wait for` a button to appear, `expect` that it’s there, and `click` it by name.

### Rules

| Rule | What must stay true |
| --- | --- |
| **FLOW-1** | Workflows run on your computer and never go to an AI, not even a misspelled one. |
| **FLOW-2** | What you fill in is always treated as plain text. It can’t turn into a command. |
| **FLOW-3** | Clicks, typing and other sensitive steps ask every time, whatever you chose under **Ask before**. |
| **FLOW-4** | If a step fails or a button isn’t found, the rest is skipped. Steps that are done stay done. |
| **FLOW-5** | Saving and deleting only work by typing. Running and listing also work by voice. |
| **FLOW-6** | The steps are saved as plain text. What you fill in isn’t saved. |

**Code and tests.** [workflows.js](app/workflows.js). Tests: [workflows](test/workflows.test.js), and a [smoke test](scripts/smoke-workflows.js) in a real window. [How to write one](docs/commands.md#save-and-replay-a-workflow)

## Screenshots and recordings

`screenshot` copies your main screen to the clipboard. `record 5` records it for 5 seconds and saves a video in Movies, or in Videos on Windows and Linux.

### Rules

| Rule | What must stay true |
| --- | --- |
| **REC-1** | A recording lasts 1 to 15 seconds and never has sound. |
| **REC-2** | The bar shows red while it records. Red is kept for recording and deleting, so it always means something. |
| **REC-3** | If an AI wants to record, Opensky asks you first, unless you chose **Never**. If you asked for it yourself with the built-in command, it starts. |
| **REC-4** | Both stay on your computer. Opensky doesn’t upload them. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/bar-recording.jpg" width="280" alt="Recording"><br>Recording<br><code>bar-recording</code></td>
</tr>
</table>

**Code and tests.** `copy_region` and `record` in [main.js](app/main.js), and the recorder in [bar.js](app/bar.js). Tests: [share](test/share.test.js), [smoke test](scripts/smoke.js).

## Command line

`opensky-cli` runs a request from a terminal or a script, without the bar. It’s for people who automate things. For now it runs from the source code.

```sh
npm run cli -- "open the downloads folder"
```

### Rules

| Rule | What must stay true |
| --- | --- |
| **CLI-1** | It uses the same commands and the same checks as the app. |
| **CLI-2** | It asks in your terminal, with a new four-digit code each time. A script can’t answer, so piping `yes` into it approves nothing. |
| **CLI-3** | Where it can’t ask or can’t tell which window is in front, it does nothing. |
| **CLI-4** | Keys come from the environment. It never reads the ones saved in the app. |

On X11 it sends a picture of all your displays, not only the main one. There’s no voice, recording, numbers or workflows yet. Typing by an AI doesn’t work on a Mac or on Windows, and nothing that needs your approval works on Windows. [The full guide](docs/cli.md)

**Code and tests.** [opensky-cli.js](bin/opensky-cli.js) starts [cli.js](app/headless/cli.js), which uses [runner.js](app/headless/runner.js), [approve.js](app/headless/approve.js), [capture.js](app/headless/capture.js), [target.js](app/headless/target.js) and [open.js](app/headless/open.js). Tests: [CLI](test/headless-cli.test.js), [runner](test/headless-runner.test.js), [approve](test/headless-approve.test.js), [capture](test/headless-capture.test.js).

## Settings

Settings open inside the bar, one page at a time. There’s no Save button, except for your instructions. Changes count right away.

| Page | What you can change | Starts as |
| --- | --- | --- |
| **Your AI** | The account or key, the model, the speed with ChatGPT, live conversation | What you chose in setup |
| **Voice** | On or off, the language, who hears you, listening when the bar opens | On, automatic, on your computer, listening. On Linux, the AI hears you if it can |
| **Ask before** | [When Opensky asks](#asking-first) | Only when it matters |
| **Access** | [Each permission](#permissions), and one test for all of them | |
| **Shortcut** | The keys that open Opensky | Ctrl + Space |
| **Show Opensky in** | Menu bar or tray, Dock or taskbar, or both | Both |
| **Open at login** | Whether it starts with your computer | Off |
| **More → What you can say** | Nothing. It’s a list to try | |
| **More → Instructions** | Up to 3,000 characters that go with every request | Empty |
| **More → Slower mouse** | Moves slowly, so you can follow along | Off |
| **More → Share button names** | Helps your AI find things. Names can include private text | Off |
| **More → Pause when I move the mouse** | How much movement counts. Linux only | Easily |
| **More → Updates** | Automatic updates, and **Check now** | On |
| **More → Set up again** | Opens setup | |

### Rules

| Rule | What must stay true |
| --- | --- |
| **SET-1** | Every row shows its current value, so you don’t have to open it to find out. |
| **SET-2** | A good default is better than another setting. New settings need a reason. |
| **SET-3** | A setting that doesn’t do anything for you isn’t shown. |
| **SET-4** | Anything that changes who gets your voice, screen or words says so on the same page. |
| **SET-5** | An update never changes something you chose, unless it tells you. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/settings.jpg" width="280" alt="Settings"><br>Settings<br><code>settings</code></td>
<td align="center" width="33%"><img src="design/screens/settings-ai.jpg" width="280" alt="Your AI"><br>Your AI<br><code>settings-ai</code></td>
<td align="center" width="33%"><img src="design/screens/settings-ai-google.jpg" width="280" alt="Your AI with a Google key"><br>Your AI with a Google key<br><code>settings-ai-google</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/settings-switch.jpg" width="280" alt="Switch AI"><br>Switch AI<br><code>settings-switch</code></td>
<td align="center" width="33%"><img src="design/screens/settings-more.jpg" width="280" alt="More"><br>More<br><code>settings-more</code></td>
<td align="center" width="33%"><img src="design/screens/settings-instructions.jpg" width="280" alt="Instructions"><br>Instructions<br><code>settings-instructions</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/settings-shortcut.jpg" width="280" alt="Shortcut"><br>Shortcut<br><code>settings-shortcut</code></td>
<td align="center" width="33%"><img src="design/screens/settings-shortcut-record.jpg" width="280" alt="Shortcut: recording"><br>Shortcut: recording<br><code>settings-shortcut-record</code></td>
<td align="center" width="33%"><img src="design/screens/settings-shortcut-taken.jpg" width="280" alt="Shortcut: already used"><br>Shortcut: already used<br><code>settings-shortcut-taken</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/win-settings.jpg" width="280" alt="Settings"><br>Settings<br><code>win-settings</code></td>
</tr>
</table>

**Code and tests.** [settings.js](app/settings.js) draws the pages. [options.js](app/options.js) is the list of what can be saved, and checks each value. Tests: [setup](test/setup.test.js), [connections](test/connections.test.js), [i18n](test/i18n.test.js).

## Menus, shortcut and login

Opensky lives where you’d look for it: in the menu bar and the Dock on a Mac, or in the tray and the taskbar on Windows. The menu says what’s going on and has the few things people open it for. If something needs you, that comes first.

The shortcut is Ctrl + Space. If that isn’t free, Opensky tries Alt + Space and then Ctrl + Alt + Space. On GNOME with Wayland, Hyprland, niri and Sway, people set the shortcut [in their desktop](docs/linux.md).

### Rules

| Rule | What must stay true |
| --- | --- |
| **HOME-1** | The menu only shows what works right now. While Opensky is busy, **Stop** is at the top. |
| **HOME-2** | If something is off, the way to fix it comes first. |
| **HOME-3** | If your Mac or another app already uses a shortcut, Opensky says so instead of promising keys that do nothing. |
| **HOME-4** | Opening at login is your choice. Opensky then waits quietly: no bar, no microphone, no sharing. |
| **HOME-5** | **Quit Opensky** really quits, including its speech and AI programs. |
| **HOME-6** | There’s only ever one Opensky running. Opening it again brings back the bar. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/menu-mac.jpg" width="280" alt="Menu bar menu"><br>Menu bar menu<br><code>menu-mac</code></td>
<td align="center" width="33%"><img src="design/screens/menu-dock.jpg" width="280" alt="Dock menu"><br>Dock menu<br><code>menu-dock</code></td>
<td align="center" width="33%"><img src="design/screens/menu-working.jpg" width="280" alt="Menu while working"><br>Menu while working<br><code>menu-working</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/menu-mic-off.jpg" width="280" alt="Menu with the microphone off"><br>Menu with the microphone off<br><code>menu-mic-off</code></td>
<td align="center" width="33%"><img src="design/screens/menu-tray.jpg" width="280" alt="Windows tray menu"><br>Windows tray menu<br><code>menu-tray</code></td>
<td align="center" width="33%"><img src="design/screens/menu-taskbar.jpg" width="280" alt="Windows taskbar menu"><br>Windows taskbar menu<br><code>menu-taskbar</code></td>
</tr>
</table>

**Code and tests.** [presence.js](app/presence.js) and [menu.js](app/menu.js) for the menus, [hotkey.js](app/hotkey.js) for the shortcut, [login.js](app/login.js) for opening at login. Tests: [presence](test/presence.test.js), [setup](test/setup.test.js), [login](test/login.test.js).

## When something is off

Things go wrong: the internet drops, a key expires, a plan runs out. Opensky says what happened, what still works and what to do next, in normal words.

| What happened | What Opensky offers |
| --- | --- |
| The microphone is off | Turn it on. Typing still works |
| There’s no internet | Try again. Built-in commands still work |
| The company didn’t accept your key | Paste a new one |
| You reached your plan’s limit | Use another AI |
| ChatGPT signed you out | Sign in |
| Your server doesn’t answer | Try again, or use another AI |
| The model on your computer stopped | Try again, or use another AI |
| A click changed nothing | Look again |
| Windows protects the window | You do one step, then **Carry on** |

### Rules

| Rule | What must stay true |
| --- | --- |
| **FIX-1** | Never a dead end. Every problem offers a next step. |
| **FIX-2** | No error codes. Name the company or the thing, then the way out. |
| **FIX-3** | Messages and logs never contain a key. |
| **FIX-4** | Opensky offers another AI. It never switches for you. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/off-offline.jpg" width="280" alt="Offline"><br>Offline<br><code>off-offline</code></td>
<td align="center" width="33%"><img src="design/screens/off-key.jpg" width="280" alt="Key not accepted"><br>Key not accepted<br><code>off-key</code></td>
<td align="center" width="33%"><img src="design/screens/off-limit.jpg" width="280" alt="Plan limit reached"><br>Plan limit reached<br><code>off-limit</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/off-signed-out.jpg" width="280" alt="Signed out"><br>Signed out<br><code>off-signed-out</code></td>
<td align="center" width="33%"><img src="design/screens/off-server.jpg" width="280" alt="Server not answering"><br>Server not answering<br><code>off-server</code></td>
<td align="center" width="33%"><img src="design/screens/off-signin.jpg" width="280" alt="Closed the sign-in"><br>Closed the sign-in<br><code>off-signin</code></td>
</tr>
</table>

**Code and tests.** [trouble.js](app/trouble.js) has every message and its buttons. Tests: [setup](test/setup.test.js), [i18n](test/i18n.test.js).

## Updates

Opensky keeps itself up to date. Once a day it asks GitHub whether there’s a new version, downloads it in the background and installs it when you quit.

### Rules

| Rule | What must stay true |
| --- | --- |
| **UPD-1** | Before the very first check, Opensky tells you that it will contact GitHub, and lets you turn it off. |
| **UPD-2** | It never restarts by itself. |
| **UPD-3** | An update is checked before it’s installed. On a Mac and on Windows, it must also be signed by the same publisher. |
| **UPD-4** | The check contains nothing about you, your settings or what you do. GitHub sees your IP address, as any website does. |
| **UPD-5** | A copy that can’t replace itself, such as the Windows ZIP, shows a link instead. |
| **UPD-6** | If the daily check fails, Opensky doesn’t bother you. It tries again later. |

### Screens

<table>
<tr>
<td align="center" width="33%"><img src="design/screens/update-daily.jpg" width="280" alt="Automatic updates"><br>Automatic updates<br><code>update-daily</code></td>
<td align="center" width="33%"><img src="design/screens/update-getting.jpg" width="280" alt="Downloading"><br>Downloading<br><code>update-getting</code></td>
<td align="center" width="33%"><img src="design/screens/update-ready.jpg" width="280" alt="Ready to restart"><br>Ready to restart<br><code>update-ready</code></td>
</tr>
<tr>
<td align="center" width="33%"><img src="design/screens/update-manual.jpg" width="280" alt="Can’t update itself"><br>Can’t update itself<br><code>update-manual</code></td>
<td align="center" width="33%"><img src="design/screens/update-asks-less.jpg" width="280" alt="Fewer questions"><br>Fewer questions<br><code>update-asks-less</code></td>
<td align="center" width="33%"><img src="design/screens/settings-updates.jpg" width="280" alt="Updates"><br>Updates<br><code>settings-updates</code></td>
</tr>
</table>

**Code and tests.** [updates.js](app/updates.js). Tests: [updates](test/updates.test.js).

## Languages

There are four different things here, and it helps to keep them apart.

| What | Languages |
| --- | --- |
| The app itself: menus, setup, settings | English, Korean, Simplified Chinese and Traditional Chinese. It follows your system, and uses English for the rest |
| Built-in commands | Full in English, more in Chinese, and [the most common phrases](app/phrases.json) in many others |
| What you say and what the AI answers | **Settings → Voice → Language**, or automatic. It depends on the speech program and your AI |
| The guides | The README in [74 languages](docs/languages/README.md) |

### Rules

| Rule | What must stay true |
| --- | --- |
| **LANG-1** | Every text in the app can be translated. Nothing is written straight into a screen. |
| **LANG-2** | There’s room for text that’s 40% longer than English, and for languages that read from right to left. |
| **LANG-3** | If the speech program doesn’t know your language, Opensky says so instead of writing nonsense. |

**Code and tests.** [i18n.js](app/i18n.js) has the translations, and [languages.js](app/languages.js) the list of languages. Tests: [i18n](test/i18n.test.js), [languages](test/languages.test.js).

## Privacy and data

[SECURITY.md](SECURITY.md) has every detail. This is the short version.

### What leaves your computer

| You use | Who gets something | What |
| --- | --- | --- |
| Built-in commands, numbers and workflows | Nobody | |
| The private AI on this computer | Nobody | |
| ChatGPT | OpenAI | Your words and pictures of your screen. Your voice only if you chose that, or on Linux |
| An API key | That company, and for OpenRouter, Vercel and TrustedRouter also the company behind the model | Your words, the recent conversation and pictures of your screen |
| A live conversation | That company, and for OpenRouter also Google | Your voice and your screen, until you stop |
| Your own server | That server | Your words, the recent conversation and pictures of your screen |
| Downloads and updates | Hugging Face, npm or GitHub | Your IP address |

### What stays on your computer

Opensky keeps these in its own folder.

| File | What’s in it |
| --- | --- |
| `preferences.json` | Your settings and instructions as plain text, and your keys, encrypted |
| `workflows.json` | Your workflows, as plain text |
| `models/` | The private AI, if you downloaded it |
| `connector/` | OpenAI’s program for ChatGPT, if you needed it |
| `gnome-session` | On GNOME, the screen you allowed, so it doesn’t ask each time |

### Rules

| Rule | What must stay true |
| --- | --- |
| **DATA-1** | Opensky doesn’t collect anything about how you use it. |
| **DATA-2** | Saved keys stay in the main part of the app. Its windows can’t read them back, and apps that Opensky opens don’t get them. |
| **DATA-3** | A new place that data goes to, a new permission or a new saved value is explained in SECURITY.md in the same change. |
| **DATA-4** | The speech and AI programs inside the app only listen on your own computer, at a secret address. |
| **DATA-5** | Opensky’s windows can’t open other pages, and have no more access than they need. |

**Code and tests.** [providers.js](app/providers.js), [preload.js](app/preload.js), [setup-preload.js](app/setup-preload.js), [menu-preload.js](app/menu-preload.js) and [review-preload.js](app/controls/review-preload.js). Tests: [preload](test/preload.test.js), [provider environment](test/provider-environment.test.js), [Codex environment](test/codex-environment.test.js).

## Windows, Mac and Linux

| | Mac | Windows | Linux |
| --- | --- | --- | --- |
| Download | Apple Silicon | x64 | x64 |
| Comes as | Installer (DMG) or ZIP | Installer or ZIP | AppImage or archive |
| Signed | Yes, and checked by Apple | Yes | No, use the checksums |
| Sends clicks and keys with | macOS itself | Windows itself | `xdotool` on X11, `wlrctl` and `wtype` on Hyprland, the system’s portal on GNOME |
| Reads button names with | Accessibility | UI Automation | AT-SPI, on X11 |

**Linux isn’t one system.** What works depends on the desktop:

| Desktop | What works |
| --- | --- |
| X11 | Everything that Linux has |
| Hyprland and Omarchy | One display. No numbers, and people set their own shortcuts |
| GNOME with Wayland | Asks once through the system, and shows its own sign while sharing. No numbers |
| niri and Sway | An experiment with four commands: `scroll`, `screenshot`, `open` and `label` |

[How to set up each Linux desktop](docs/linux.md)

**Code and tests.** [native.js](app/native.js), [linux.js](app/linux.js), [gnome.js](app/gnome.js) with [its helper](app/gnome-portal.py), and [wayland.js](app/wayland.js) for niri and Sway. Tests: [Linux](test/linux.test.js), [GNOME](test/gnome.test.js), [Wayland](test/wayland.test.js), [Windows keys](test/windows-extended-keys.test.js).

## How the app is put together

Opensky is an [Electron](https://www.electronjs.org) app in plain JavaScript. There’s no framework and no build step for the code. One main process decides and acts. The windows only show things and report what you pressed.

```mermaid
flowchart LR
  subgraph W["Windows. They show and report"]
    bar["Bar and settings"]
    review["Question"]
    overlay["Marks and pointer"]
    setup["Setup and practice"]
    menu["Menu"]
  end
  subgraph M["Main process. It decides and acts"]
    main["main.js"]
    commands["Commands"]
    guard["Checks and questions"]
    client["The AI you chose"]
  end
  subgraph C["Your computer"]
    driver["Mouse, keyboard, screen"]
    whisper["Speech program"]
    model["Private AI"]
  end
  bar <--> main
  setup <--> main
  menu <--> main
  main --> overlay
  main --> commands
  main --> guard
  guard <--> review
  guard --> driver
  main <--> client
  client <--> whisper
  client <--> model
  client <-->|"if you chose one online"| cloud["OpenAI, Google and others"]
```

**One idea to know: the epoch.** [main.js](app/main.js) has a number called `epoch`. Every Stop and every new request raises it. Work that takes time remembers the number it started with, and checks it again before doing anything. If it’s different, the work is out of date and ends there. That’s how Stop really stops things.

### The files

| Part | Files |
| --- | --- |
| Where everything comes together | [main.js](app/main.js) |
| Understanding a request | [commands.js](app/commands.js), [shortcuts.js](app/shortcuts.js), [phrases.json](app/phrases.json), [languages.js](app/languages.js), [conversation.js](app/conversation.js), [workflows.js](app/workflows.js) |
| Checks, questions and numbers | Everything in [app/controls](app/controls) |
| Mouse, keyboard and screen | [native.js](app/native.js), [pointer.js](app/pointer.js), [input-guard.js](app/input-guard.js), [paste.js](app/paste.js), [share.js](app/share.js), [linux.js](app/linux.js), [gnome.js](app/gnome.js), [wayland.js](app/wayland.js), [windows-apps.js](app/windows-apps.js) |
| Voice | [audio.js](app/audio.js), [speech.js](app/speech.js), [whisper.js](app/whisper.js), [local-services.js](app/local-services.js) |
| Choosing an AI | [ai.js](app/ai.js), [providers.js](app/providers.js), [connections.js](app/connections.js), [connector.js](app/connector.js), [on-device.js](app/on-device.js), [download.js](app/download.js), [gateway-url.js](app/gateway-url.js) |
| ChatGPT | [codex.js](app/codex.js) |
| API keys and your own server | [chat-completions.js](app/chat-completions.js) and [chat-stream.js](app/chat-stream.js) are shared. Then [openai.js](app/openai.js), also for Google without live, [openrouter.js](app/openrouter.js), [vercel.js](app/vercel.js), also for your own server, [deepseek.js](app/deepseek.js), [trustedrouter.js](app/trustedrouter.js) |
| Live conversations | [gemini.js](app/gemini.js), [gemini-wire.js](app/gemini-wire.js), [realtime.js](app/realtime.js), [minicpm.js](app/minicpm.js) |
| Private AI, Ollama and Studio | [local-vision.js](app/local-vision.js) |
| Windows | [bar.js](app/bar.js), [settings.js](app/settings.js), [setup-window.js](app/setup-window.js), [setup.js](app/setup.js), [coach.js](app/coach.js), [helper.js](app/helper.js), [menu.js](app/menu.js), [overlay.js](app/overlay.js), [label.js](app/label.js) |
| The bridge between windows and main | [preload.js](app/preload.js), [setup-preload.js](app/setup-preload.js), [menu-preload.js](app/menu-preload.js), [review-preload.js](app/controls/review-preload.js) |
| Looks | [tokens.css](app/tokens.css), [ui.css](app/ui.css), [ui.js](app/ui.js), [wave.js](app/wave.js), [sky.js](app/sky.js), [examples.js](app/examples.js) |
| Living on your computer | [presence.js](app/presence.js), [hotkey.js](app/hotkey.js), [login.js](app/login.js), [permissions.js](app/permissions.js), [updates.js](app/updates.js), [visibility.js](app/visibility.js), [bar-bounds.js](app/bar-bounds.js), [options.js](app/options.js), [trouble.js](app/trouble.js), [i18n.js](app/i18n.js) |
| Command line | Everything in [app/headless](app/headless) |

## Testing and releasing

| Check | What it does | When |
| --- | --- | --- |
| `npm run check` | Formatting and all automated tests, with pretend desktops and pretend AIs | Every code change |
| `npm run smoke` | Opens real Opensky windows with a pretend screen. Doesn’t contact an AI | Anything people see, or that touches the desktop |
| `npm run audit:deps` | Checks the packages we depend on | Changes to packages |
| `npm run pack` | Builds the app on your computer, as **Opensky Dev** | Changes to packaging |

Every pull request runs these on Mac, Windows and Linux. The same job builds the app and, on Mac and Windows, tries the packaged speech and AI programs.

What automated tests can’t tell us is how Opensky feels on a real computer: your microphone, your display, your apps. That’s why a report such as “I tried this on Windows 11 and it worked” is so useful.

For a release, the Mac and Windows downloads are signed, the Mac one is also checked by Apple, and [a separate job](.github/workflows/verify-downloads.yml) downloads what was published and checks it. Only [the maintainer](GOVERNANCE.md) publishes releases. [Every step](CONTRIBUTING.md#package-a-build)

## What isn’t done yet

Things we know about. [The roadmap](ROADMAP.md) says what comes next, and [the open issues](https://github.com/saadkamal/opensky/issues) have the bugs.

| Gap | Where |
| --- | --- |
| Speech isn’t in the Linux download | [Voice](#voice) |
| The 0.9 look needs a try on real Windows and Linux desktops | [Setup](#setup) |
| We need a result from Windows 11 with Smart App Control on | [Windows](#windows-mac-and-linux) |
| The private AI hasn’t been measured on a PC without a graphics card | [Your AI](#your-ai) |
| The ChatGPT connector needs a try on a computer that never had it | [Your AI](#your-ai) |
| The tile you drag into System Settings stays at the bottom of the screen. It should follow the window | [Permissions](#permissions) |
| The cursor and highlight ring from the design aren’t built. The pointer mark does both jobs | [Pointing things out](#pointing-things-out) |
| Numbers, and finding a button by its name, don’t work on Wayland | [Numbers](#numbers) |
| Only the main screen is supported | [Seeing the screen](#seeing-the-screen) |

## Your first day

1. **Use it.** [Download Opensky](README.md#download), go through setup and do the three practice tasks. Then try “Show numbers”, and press Stop in the middle of something.
2. **Read [what happens when you ask for something](#what-happens-when-you-ask-for-something)** and [asking first](#asking-first). Those two explain most decisions in the code.
3. **Look through [every screen](design/SCREENS.md)**, or open [the prototype](design/prototype.html) in your browser and click around.
4. **Run it yourself.** You need Node.js 24. [CONTRIBUTING.md](CONTRIBUTING.md#run-a-local-copy) has the commands.
5. **Follow one request through the code.** Start at `run` in [main.js](app/main.js) with “scroll down”, then with something only an AI can do.
6. **Read [the security page](SECURITY.md)** before you change anything that clicks, types, asks or sends.
7. **Pick something small.** Until 31 December 2026 we’re [focusing on fixing bugs](ANNOUNCEMENT.md), so a bug you can reproduce is the best place to start.

## Words we use

| Word | What we mean |
| --- | --- |
| Bar | The small strip where you talk or type to Opensky |
| Built-in command | A request Opensky understands without an AI |
| Batch | The 1 to 8 steps an AI sends at once |
| Step or action | One thing Opensky does, such as a click |
| Question, review or approval | The window that asks before something that matters. The code says review |
| Mark | A label, box or line on your screen. It never clicks |
| Overlay | The see-through window that marks are drawn in |
| Control | A button, link, tab or similar that Opensky knows by name |
| Frame | One picture of the screen |
| Live conversation | An AI that hears you directly and follows along |
| Connection or provider | The AI you chose, and how Opensky reaches it. The code says both |
| Connector | OpenAI’s Codex program, which handles signing in with ChatGPT |
| Driver | The code that sends clicks and keys on one system |
| Takeover | You start typing or open the bar, so Opensky pauses |

## Keeping this guide true

A guide like this is only useful if you can trust it, so it changes together with the app.

- **You changed how something behaves?** Update its rule and table here in the same pull request.
- **You built something new?** Give it a section with the same parts, a row in [everything at a glance](#everything-at-a-glance) and its files in [the list](#the-files).
- **You fixed a gap?** Remove it from [what isn’t done yet](#what-isnt-done-yet).
- **You found something here that isn’t true?** That’s a bug, either in the guide or in the app. [Tell us](https://github.com/saadkamal/opensky/issues/new?template=bug.yml).

`npm run check` makes sure that every screen is in this guide, that every link to a file works and that no two rules share a name. It can’t tell whether a sentence is still right. That’s up to us.
