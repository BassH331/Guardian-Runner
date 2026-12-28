# Offline Bug Guide: Aider + Qwen (Explain Only)

Use this when you find a bug in Guardian Runner and have no internet.

**The rule:** the AI explains. You change the code. The AI never edits your files.

---

## 1. What each tool can and can't do

### Aider (in the VS Code terminal)
**Can:**
- Read your project files and build a map of what is in them
- Explain what a file or function does
- Point to which files are probably involved in a bug
- Explain why a bug might happen
- Tell you in words how it could be fixed
- Review a fix you wrote and say what could go wrong

**Can't:**
- Run your game for you (you run it)
- Be trusted blindly (it is a small model and sometimes makes things up)
- Handle a huge number of files at once

### Qwen in the Ollama GUI
**Can:**
- Explain any code you paste in
- Explain an error message or traceback
- Suggest what might be wrong, and how to fix it
- Suggest test ideas

**Can't:**
- See your files (you must paste the code)
- Run anything
- Remember your whole project (only what is in the chat)

### Which one to use
| Situation | Use |
|---|---|
| One function, you know where it is | Ollama GUI (paste it) |
| You don't know which files are involved | Aider |
| Bug spans 2 to 4 files | Aider |
| You have an error message | Either one |

---

## 2. One-time setup (do this while you have internet)

1. Make sure the model is downloaded. In a terminal run `ollama list` and look for `qwen2.5-coder:7b`. If it is missing: `ollama pull qwen2.5-coder:7b`
2. Install aider if you haven't: `pip install aider-chat`
3. Run aider once in your project so it caches everything it needs.
4. Create a file called `.aider.model.settings.yml` in your project folder with this inside:

```yaml
- name: ollama_chat/qwen2.5-coder:7b
  extra_params:
    num_ctx: 16384
```

Why: Ollama's default memory for a chat is tiny and it silently cuts off your code. This makes it bigger. If your computer gets slow or runs out of memory, change `16384` to `8192`.

5. Create a file called `.aider.conf.yml` in your project folder with this inside:

```yaml
model: ollama_chat/qwen2.5-coder:7b
chat-mode: ask
auto-commits: false
dry-run: true
analytics-disable: true
check-update: false
```

What each line does:
- `chat-mode: ask` aider can only answer questions, not edit
- `dry-run: true` extra safety, aider is not allowed to write changes to files
- `auto-commits: false` aider will not save anything to git for you
- The last two stop it trying to reach the internet

If you want to be extra safe, add this at the top of your project too: you will use `/read-only` in step 4 below.

---

## 3. Start it every time

1. Open Ollama (make sure it is running).
2. In VS Code open your project, then open the terminal with **Ctrl+`**
3. Set the Ollama address.
   - Windows PowerShell: `$env:OLLAMA_API_BASE="http://127.0.0.1:11434"`
   - Mac or Linux: `export OLLAMA_API_BASE=http://127.0.0.1:11434`
4. Run: `aider`

Because of your config file, it starts in explain-only mode.

If it complains that the folder is not a git repo, you can either run `git init` once, or start with `aider --no-git`.

You can also start it with everything typed out instead of using the config file:

```
aider --model ollama_chat/qwen2.5-coder:7b --chat-mode ask --dry-run --no-auto-commits --analytics-disable --no-check-update
```

---

## 4. Aider commands you need

Type these inside aider.

| Command | What it does |
|---|---|
| `/read-only file.py` | Lets aider read the file but **never change it**. Safest way to add files. |
| `/add file.py` | Adds a file so aider can read it (in ask mode it still won't edit) |
| `/drop file.py` | Removes a file from the chat |
| `/ls` | Shows which files aider currently has |
| `/map` | Shows aider's overview of your whole project |
| `/tokens` | Shows how full the model's memory is |
| `/run python main.py` | Runs your game and offers to send the output (errors) into the chat |
| `/clear` | Clears the chat history but keeps your files. Use this when answers start to get strange. |
| `/help` | Lists all commands |
| `/exit` | Quits |

**Use `/read-only` for your files, not `/add`.** Then even a mistake cannot change your code.

**Never type `/code`, `/architect`, or `/undo`.** Those are for editing. You don't need them.

Keep the chat to 1 to 4 files at a time. More than that and a 7B model gets confused.

---

## 5. The bug-hunting routine

### Step 1: Write the bug down (30 seconds)
Three lines:
- What I did:
- What I expected:
- What actually happened:

Example:
- I picked up the shield.
- I expected to take no damage.
- The shield icon shows, but my health still goes down.

### Step 2: Find the code yourself in VS Code
- **Ctrl+Shift+F** searches the whole project. Search a word connected to the bug ("shield", "damage", "Game Over").
- Click a function and press **F12** to jump to it.
- **Shift+F12** shows everywhere it is used.
- **Alt+Left** goes back.

### Step 3: Don't know what code runs what? Use the Call Stack
1. Click left of a line number to put a red dot (breakpoint) in the code you think is involved.
2. Press **F5** to run the game with the debugger.
3. Make the bug happen in the game.
4. VS Code pauses. Look at the **Call Stack** panel (top left). It lists every function that led here, in order. Click any one to jump to it.
5. Hover over variables to see their real values.

### Step 4: Ask aider
Start aider (section 3), then:

```
/read-only path/to/file1.py
/read-only path/to/file2.py
```

If you don't know the files, skip the `/read-only` and just describe the bug. Aider will suggest which files matter. Then add those.

Then paste your question (templates are in section 6).

### Step 5: Check its answer against the real code
Read the lines it mentions in VS Code. If the code doesn't match what it says, it is guessing. Ask again, or add the right file.

### Step 6: Make the fix yourself
Edit in VS Code. Run the game. Repeat the exact steps from Step 1 to check it is fixed. Then try one nearby case to make sure you didn't break something else.

### Step 7 (optional): Ask for a review of your fix
Paste your changed function and ask the review question from section 6.

---

## 6. Question templates (copy and fill in)

**Always start with this line so it never writes code for you:**
> Do not write or change any code. Only explain in plain English.

### I don't know where the bug is
```
Do not write or change any code. Only explain in plain English.

Bug: [what happened]
Expected: [what should happen]
Steps: [what I did]

Which files and functions in this project are most likely involved? List them in order of how likely they are, and say why.
```

### Explain a function
```
Do not write or change any code. Only explain in plain English.

Explain [function name] in [file name] step by step. What goes in, what comes out, and what else does it call?
```

### Find the reason for the bug
```
Do not write or change any code. Only explain in plain English.

Bug: [what happened]
Expected: [what should happen]
At my breakpoint I saw: [variable values]

Walk through [function name] line by line. Where could this go wrong, and why? Tell me what the fix would be in words.
```

### Explain an error message
```
Do not write or change any code. Only explain in plain English.

I got this error:
[paste the full error]

What does it mean, which line caused it, and what should I check?
```

### Map how the game works
```
Do not write or change any code. Only explain in plain English.

Look at [main file]. List the main loop and every function it calls each frame. For each one, give one sentence on what it does and which file it is in.
```
Do this once, then save the answer in a `NOTES.md` file so you don't have to ask again.

### Review my fix
```
Do not write or change any code. Only explain in plain English.

This is my change: [paste]
The bug was: [short description]

Will this fix it? What cases could it miss? Could it break anything else?
```

---

## 7. Using the Ollama GUI (when you don't need aider)

1. Open the Ollama app, pick `qwen2.5-coder:7b`.
2. Paste the function (and the function that calls it) and use the same templates from section 6.
3. Keep each chat about one bug. Start a new chat for the next bug.
4. If the chat is long and answers get worse, start a new one.

---

## 8. Rules for good answers from a small model

- **Be specific.** "Shield doesn't block damage" works. "The game is broken" does not.
- **Less is more.** 1 to 4 files, not the whole project.
- **Give real evidence.** Paste error messages and the variable values from your breakpoint.
- **One question at a time.**
- **Always check against the real code.** It can sound sure and be wrong.
- **If it contradicts itself or gets weird:** type `/clear` and ask again with a shorter question.
- **If it picked the wrong file:** add the right one yourself.

---

## 9. Quick fixes when something goes wrong

| Problem | Fix |
|---|---|
| Aider can't connect | Is Ollama running? Did you set `OLLAMA_API_BASE`? |
| Model not found | Run `ollama list` and copy the exact name into your config |
| Answers ignore my code or seem cut off | Raise `num_ctx` (e.g. 16384), or add fewer files |
| Very slow or computer freezes | Lower `num_ctx` to 8192, close other programs |
| It starts rewriting code | Say "Do not change code, only explain", check you are in ask mode (the prompt should say `ask>`), and use `/read-only` |
| Answers get strange after a long chat | `/clear` |
| Aider says "not a git repo" | Run `git init` once, or start with `aider --no-git` |

---

## 10. Cheat sheet

```
Start:        aider
Add safely:   /read-only file.py
See files:    /ls
Project map:  /map
Run game:     /run python main.py
Reset chat:   /clear
Quit:         /exit

VS Code:
  Search project:   Ctrl+Shift+F
  Go to function:   F12
  Who uses this:    Shift+F12
  Go back:          Alt+Left
  Debug:            F5 (red dot = breakpoint)
  Who called what:  Call Stack panel while paused
```

**Remember:** the AI explains, you read the code, you make the change.

Get some sleep. The bug will still be there tomorrow.
