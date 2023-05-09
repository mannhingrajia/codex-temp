# Codex
A monorepo with all of UBC AeroDesign's software. This is the software touched by the 
software team, so it does not include the analysis scripts used by the mechanical subteams
or the firmware used by the electrical subteams.


## Modules
A module is a project that accomplishes some individual task. Each module has
its own folder, and is self-contained. Each module has its own README, which
describes the module in detail. A short description of each module is given below.

### [Atlas](/atlas/README.md)
This module currently combines Atlas and Icarus. Atlas is a Streamlit web-app that displays
the gps locations of the plane and predictions. Icarus displays the altitude of the plane
and PADA. Previously in the [atlas](https://github.com/ubcaerodesign/atlas) repo.

### [Gamer GUI](/gamer-gui/README.md)
Fast PySide6 (Qt) GUI for ground station operations like manually labelling targets,
changing the state of the plane, and sending the drop PADA command to the plane. Previously 
in the [gamer-gui](https://github.com/ubcaerodesign/gamer-gui) repo.

### [Mercury](/mercury/README.md)
Python script on the ground that distributes flight data and images to every microservice
on the ground. Previously in the [mercury](https://github.com/ubcaerodesign/mercury) repo.

### [Plane](/plane/README.md)
Python script running on the plane, which gathers data from the sensors and camera and 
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
The member will then create a branch and work on the feature. The member should take
a screen recording of the feature working and post it in the issue. The lead will then review the code and video
and request changes or merge the branch into main.