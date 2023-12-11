# Gamer GUI
Preliminary design:

![](assets/gamer-gui-latest.png)

## Concept
Gamer GUI is a graphical user interface
that allows the payload specialist (person on the ground with a laptop)
to manually identify targets on the screen with their mouse to generate predicted landing zones using the X-algorithm.

This is to compete with the machine learning algorithm (Vision) which is also trying to detect targets
on screen. The difference is that the machine learning algorithm operates much faster but we have much less certainty
in its output because we can't guarantee its robustness since we can't test much on the competition field. 
This contrasts to our brains, which will operate slower because we're clicking with a mouse, but which 
will have much higher certainty because even a toddler could point out the disc on a field of grass.

## Architecture
The input of Gamer GUI is images with an ID corresponding to the image. This id is used to match the image to
the gps data. This way, we don't have to worry about synchronizing the images with the gps data. The gps data is 
fetched for the few images that we select by doing binary search using the image id, which is a very fast operation.

The output of Gamer GUI is GPS predictions for targets.


## Some useful patterns for this repo:
```
Steps in order to run PySide6 and QT Designer:
 - to run the QT Designer: pyside6-designer. Make a new project or open an existing one e.g. gamergui.ui
 - save whatever window you create into the project file name it is as .ui file
 - use terminal to convert UI file to a PY file: pyside6-uic gamergui.ui -o ui_gamergui.py
 - now there should be a py file in the project that creates the ui you designed in qt
```


## Angel
Angel is a machine learning model that finds targets in images automatically using YOLOv7. It is run
automatically when the payload specialist clicks on images in Gamer GUI. 