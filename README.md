# rdebug

**Write small scripts to debug remote machines.**

`rdebug` lets you run quick **Python or shell scripts over SSH**, turning manual remote operations into **simple, reproducible debug scripts**.

Instead of repeatedly typing SSH commands, you can describe your debugging steps in a small script and run it directly from your local environment.

It feels like running code locally — but the operations happen on a remote machine.

---

# Why rdebug

During development or debugging, remote machines are often involved:

* modifying configuration files
* uploading binaries
* restarting services
* checking logs
* mounting disks
* adjusting permissions

A typical workflow often looks like this:

```bash
ssh dev
vim /etc/app/config.yaml
systemctl restart app
exit
```

Or:

```bash
scp config.yaml dev:/etc/app/
ssh dev
chmod 644 /etc/app/config.yaml
systemctl restart app
```

These operations are simple, but when you're debugging, they happen frequently.

`rdebug` lets you write those steps as a **small script** and run them instantly from your IDE or terminal.

---

# Key Idea

Instead of treating SSH as an interactive terminal session, treat it as **a programmable debugging tool**.

Write your remote operations like this:

```python
session.upload("config.yaml", "/etc/app/config.yaml")
session.cmd("systemctl restart app")
session.cmd("tail -n 20 /var/log/app.log")
```

Save the file and run:

```bash
rdebug debug.py
```

Now your remote debugging steps are:

* written in Python
* editable in your IDE
* easy to rerun
* easy to modify

---

# Features

## Python Debug Scripts

Write remote debugging steps in Python.

```python
session.upload("config.yaml", "/etc/app/config.yaml")
session.cmd("systemctl restart app")
```

Python gives you:

* conditions
* loops
* parsing
* full programming power

without fighting shell syntax.

---

## Shell-style Quick Scripts

You can also write lightweight shell-style scripts.

Example:

```
#upload config.yaml /etc/app/config.yaml
systemctl restart app
tail -n 20 /var/log/app.log
```

Run it with:

```bash
rdebug debug.sh
```

---

## Local Development Experience

All scripts are written **locally**, which means:

* use your favorite editor
* enjoy syntax highlighting
* use Git for version control
* run scripts from your IDE

Example workflow:

1. edit config.yaml
2. press **build/run shortcut**
3. rdebug uploads and applies it

No need to manually reconnect to SSH every time.

---

## Python + Shell Hybrid

You can combine Python logic with shell execution:

```python
session.upload("config.yaml", "/etc/app/config.yaml")

if session.exists("/mnt/data"):
    session.cmd("mount /mnt/data")

session.cmd("systemctl restart app")
```

---

# Installation

```bash
pip install rdebug
```

---

# Quick Start

Create a Python debug script:

```python
# deploy.py

session.upload("config.yaml", "/etc/app/config.yaml")
session.cmd("chmod 644 /etc/app/config.yaml")
session.cmd("systemctl restart app")
```

Run it:

```bash
rdebug deploy.py
```

---

# Running Shell Scripts

You can also run shell-style scripts:

```
#upload build/app /usr/local/bin/app
chmod +x /usr/local/bin/app
systemctl restart app
```

Run:

```bash
rdebug deploy.sh
```

---

# Configuration

Create a `config.py` in your working directory:

```python
HOSTS = [
    {
        "host": "192.168.1.10",
        "user": "root"
    }
]
```

`rdebug` will automatically load this configuration.

---

# Example Workflow

Debugging a service might look like this:

```python
session.upload("config.yaml", "/etc/app/config.yaml")
session.cmd("systemctl restart app")
session.cmd("journalctl -u app -n 20")
```

Edit your config locally, then run:

```
rdebug debug.py
```

Repeat as needed.

---

# Philosophy

`rdebug` is designed for **development-time remote debugging**.

It is not a replacement for configuration management tools like Ansible.

Instead, it focuses on:

* small scripts
* quick iteration
* developer-friendly workflows

---

# When to Use rdebug

rdebug works well when you:

* debug remote services
* test configuration changes
* deploy small changes frequently
* interact with development servers
* work with embedded devices or remote machines

---

# When Not to Use It

For large-scale infrastructure automation, tools like Ansible may be more appropriate.

`rdebug` focuses on **fast, lightweight debugging workflows**.

---

# License

MIT License
