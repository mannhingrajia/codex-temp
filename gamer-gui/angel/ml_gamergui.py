"""Streamlit GUI to test models and see their predictions."""
import streamlit as st
from angel import Angel
import cv2
import os


class ML_Gamer_GUI:
    angel = None
    uploaded_file = None

    def angel_setup(self):
        self.angel = Angel()
        self.angel.setup()

    def __init__(self):
        self.angel_setup()

        st.title("ML Gamer GUI Mock-Up")

        image_container = st.container()
        upload_container = st.container()
        processed_container = st.container()

        with upload_container:
            st.subheader("Upload Image")
            self.uploaded_file = st.file_uploader(
                "Choose an image...", type=["jpg", "png"]
            )

        with image_container:
            if self.uploaded_file is not None:
                self.img_path = self.uploaded_file.name
                image = st.image(self.uploaded_file)

        with processed_container:
            if self.uploaded_file is not None:
                # get the image path from the file uploader
                print(os.getcwd())
                image_path = (
                    os.getcwd() + r"\gamer-gui\data\\" + self.uploaded_file.name
                )
                print(image_path)
                img = cv2.imread(image_path)
                # Create a list to store the yielded values
                coordinates = list(self.angel.predict(img))
                coordinates_tuple = coordinates[0]

                # draw a circle on the image
                cv2.circle(img, coordinates_tuple, 2, (255, 255, 255), -1)

                # display image
                image = st.image(img)


if __name__ == "__main__":
    ml_gamer_gui = ML_Gamer_GUI()
