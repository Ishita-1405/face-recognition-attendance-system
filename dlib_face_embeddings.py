'''
Create face embeddings for all the faces in the dataset/train directory
'''

import pickle
from imutils import paths
import cv2
import face_recognition
import os
from parameters import DLIB_FACE_ENCODING_PATH, DATASET_PATH

def create_face_embeddings():
    '''
    This function creates face encodings for all the faces in the dataset directory
    '''

    # Get all image paths
    imagePaths = list(paths.list_images(DATASET_PATH))
    
    print("[INFO] Found {} images".format(len(imagePaths)))

    # initialize the list of known encodings and known names
    knownEncodings = []
    knownNames = []

    # loop over the image paths
    for (i, imagePath) in enumerate(imagePaths):

        print("[INFO] processing image {}/{}".format(i + 1, len(imagePaths)))

        # extract person name from folder name
        name = imagePath.split(os.path.sep)[-2]

        # read image
        image = cv2.imread(imagePath)

        if image is None:
            print(f"[WARNING] Could not read image: {imagePath}")
            continue

        # convert BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # detect face encodings
        encodings = face_recognition.face_encodings(
            image,
            num_jitters=10,
            model='large'
        )

        # check if face found
        if len(encodings) > 0:
            knownEncodings.append(encodings[0])
            knownNames.append(name)
        else:
            print(f"[WARNING] No face found in {imagePath}")

    # create data folder if not exists
    os.makedirs(os.path.dirname(DLIB_FACE_ENCODING_PATH), exist_ok=True)

    # save encodings
    print("[INFO] serializing encodings...")
    data = {"encodings": knownEncodings, "names": knownNames}

    with open(DLIB_FACE_ENCODING_PATH, "wb") as f:
        f.write(pickle.dumps(data))

    print("[INFO] Done. Encodings saved.")

if __name__ == '__main__':
    create_face_embeddings()