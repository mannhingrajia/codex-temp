# Codex
A monorepo with all of UBC AeroDesign's software. This is the software touched by the
software team, so it does not include the analysis scripts used by the mechanical subteams
or the firmware used by the electrical subteams.

## Setup
### Python
This repo uses Python 3.9.13. It has to use that exact version because of Poetry and the dependencies not being happy with
certain Python 3.9 versions.

To install Python 3.9.13, go to https://www.python.org/downloads/release/python-3913/ and download the installer for your OS and run it.
Make sure you check the box that says "Add Python 3.9 to PATH" while installing. You should be able to run `python --version`
in your terminal after installing properly. Keep in mind that terminals usually need to be restarted for PATH changes to take effect.

### Poetry
This monorepo uses [Poetry](https://python-poetry.org/) to manage dependencies.
Poetry is a fancy way of managing packages, and in theory it keeps things more consistent than if we just used pip and
a `requirements.txt` file because it handles package version constraints with minimal user headache. Once you start
contributing, you should read [Poetry's documentation](https://python-poetry.org/docs/basic-usage/) to figure out how to use it.

To get started, install Poetry by following the instructions for your OS [here](https://python-poetry.org/docs/#installation).
Make sure you add Poetry to your PATH, so your terminal knows where to look for it.
Ask for help/Google this if you don't know how.
When installed, you should be able to run `poetry --version` in your terminal and see the version number.

With Poetry installed, you should set up a virtual environment. Poetry normally creates
a different directory for virtual environments, but I recommend creating your own virtual environment first, which
Poetry will respect, so that you can activate it like you normally would with a pip-only project. Sometimes for me, it doesn't respect
my local venv anyway, so if it does its own thing just use the Poetry venv.

To create a virtual environment, follow these steps:

1. `python --version` to make sure you're using Python 3.9.13
2. `python -m venv .venv` to create a virtual environment in a directory called .venv
3. `source .venv/bin/activate` (Linux) or `.\.venv\Scripts\activate` (Windows) to activate the virtual environment
4. If you haven't already, git clone Codex into your local system and navigate to the root of the repo
5. `poetry install` to install all dependencies
6. `pre-commit install` to set up pre-commit code formatting (see [this](https://medium.com/gousto-engineering-techbrunch/automate-python-code-formatting-with-black-and-pre-commit-ebc69dcc5e03))

To work within the same virtual environment (venv) for future sessions, run the activate command again.


## Modules
This monorepo is composed of modules. A module is a project that accomplishes some individual task.

Each module has its own folder, and is self-contained. Each module has its own README, which
describes the module in detail. A short description of each module is given below.

TODO add diagram of the system

### [Atlas](/atlas/README.md)
This module currently combines Atlas and Icarus. Atlas is a Streamlit web-app that displays
the GPS locations of the plane and predictions, for human verification. Icarus displays the altitude of the plane
and PADA, which is a competition requirement. Previously in the [atlas](https://github.com/ubcaerodesign/atlas) repo.

### [Gamer GUI](/gamer-gui/README.md)
Fast PySide6 (Qt) GUI for ground station operations like manually labelling targets,
changing the state of the plane, and sending the drop PADA command to the plane. Previously
in the [gamer-gui](https://github.com/ubcaerodesign/gamer-gui) repo.

### [Mercury](/mercury/README.md)
Python script on the ground that distributes flight data and images to every microservice
on the ground. Previously in the [mercury](https://github.com/ubcaerodesign/mercury) repo.

### [Plane](/plane/README.md)
Python script running on the plane, which manages the state of the plane and gathers data from the sensors/camera and
sends it to the server. Previously in the [spirit](https://github.com/ubcaerodesign/spirit) repo.

### [Vision](/vision/README.md)
Python script that uses a trained YoloV7 model to detect targets in images and apply
the X algorithm to determine the GPS location of targets. Previously in the
[vision](https://github.com/ubcaerodesign/vision/tree/vision-refactor) repo.

## Testing
Code written by UBC AeroDesign is flawless and bug-free. I'm not even sure why we have
documentation, given that the code is perfectly intuitive and self-documenting.

In reality, we often just don't get around to testing because the frameworks we've chosen are hard to test with
(PySide, Streamlit, code that communicates with servers/databases, etc.)

## Contributing
Usually, a lead will create a GitHub issue for a task, and assign it to a member.
The member will then create a branch and work on the feature. The member should submit a pull request (PR) when the feature
is complete and attach a screen recording of the feature working. For integration features, note that a live demo might
be preferred - arrange a time to do this with a lead. The leads will then review the PR and either request changes or merge your branch into main.


### Snapshots
Snapshots are moments in time, with a commit hash, where the system was working. It is useful to have a bedrock to return
to when things break.

5/19/2023:
1. Set up the poetry environment with `poetry install` and activate the virtual environment if not already activated
2. Install and run Redis (Memurai if on Windows)
3. Open 3 different VSCode windows and run these in the terminals:
    1. `python plane/plane.py` should start printing that it is sending fake images
    2. `python mercury/main.py` should start receiving images and adding them to the database/publishing to the GUI
    3. `python gamer-gui/main.py` should be receiving and displaying images on the GUI. You should be able to control the state of the plane with the UI
