# Gamer GUI
Preliminary design:

![](gamer_gui.png)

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
The input of Gamer GUI is images with an ID corresponding to the image. This id can be 

The output of Gamer GUI is a gps prediction if it is using pygeodesy directly (to be decided). It might
also influence plane state, we will see.


# Some useful patterns for this repo:
```
Steps in order to run PySide6 and QT Designer:
 - remember to create a requirements text file - python 3.9.13
 - enter into the terminal: pip install pyside6
 - to run the QT Designer: pyside6-designer. Make a new project or open an existing one e.g. gamergui.ui
 - save whatever window you create into the project file name it is as .ui file
 - use terminal to convert UI file to a PY file: pyside6-uic whatever.ui -o whatever.py
 - now there should be a py file in the project that creates the ui you designed in qt
```


```python
#to run the fake generator
from fake_generator import generator
gen = generator()
while True: # or event loop
  data, image = next(gen)
  # do stuff with data and image
```

```python
### measure timestep

from timeit import default_timer as timer
old_time = timer()

while True:
  time = timer()
  print(f"Step time: {time-old_time:.3f}")
  old_time = time
  # do a bunch of time intensive stuff, so that old_time becomes old
```