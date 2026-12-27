import streamlit as st
import numpy as np
from PIL import Image
from tensorflow.keras.models import load_model
from streamlit_drawable_canvas import st_canvas

# CONFIGURAZIONE
st.set_page_config(
    page_title="Digit Recognition",
    page_icon="🔢",
    layout="centered"
)

# CARICAMENTO MODELLO
@st.cache_resource
def load_digit_model():
    return load_model("modello.h5", compile=False)

model = load_digit_model()

# INTERFACCIA
st.title("Handwritten Digit Recognition")
st.write("Disegna una cifra da 0 a 9 nel canvas.")

# CANVAS
stroke_width = st.slider(
    "Spessore del tratto",
    min_value=1,
    max_value=50,
    value=20
)

# Inizializza un contatore per resettare il canvas quando premi Cancella
if "canvas_key" not in st.session_state:
    st.session_state["canvas_key"] = 0

canvas_result = st_canvas(
    fill_color="rgba(0, 0, 0, 0)",
    stroke_width=stroke_width,
    stroke_color="#000000",
    background_color="#FFFFFF",
    height=280,
    width=280,
    drawing_mode="freedraw",
    return_image_data=True,
    display_toolbar=False,  # Nasconde la barra tagliata su telefono
    key=f"digit_canvas_{st.session_state['canvas_key']}"
)

# PULSANTI AFFIANCATI
col1, col2 = st.columns(2)

with col1:
    riconosci_btn = st.button("Riconosci numero", type="primary", use_container_width=True)

with col2:
    if st.button("Cancella", use_container_width=True):
        st.session_state["canvas_key"] += 1
        st.rerun()

# PULSANTE PREVISIONE
if riconosci_btn:

    if canvas_result.image_data is not None:

        # Conversione immagine RGBA -> grayscale
        image = Image.fromarray(
            canvas_result.image_data.astype("uint8")
        ).convert("L")

        # Ridimensionamento
        image = image.resize((28, 28))

        # Conversione in array e normalizzazione
        image_array = np.array(image) / 255.0

        # Aggiunta dimensioni batch e canale
        image_array = np.expand_dims(
            image_array,
            axis=(0, -1)
        )

        # Predizione
        prediction = model.predict(
            image_array,
            verbose=0
        )

        predicted_class = int(np.argmax(prediction))

        confidence = float(np.max(prediction)) * 100

        # RISULTATO
        st.success(f"Cifra riconosciuta: {predicted_class}")

        st.metric(
            "Confidence",
            f"{confidence:.2f}%"
        )

        # Anteprima immagine 28x28
        st.subheader("Immagine elaborata")

        st.image(
            image,
            width=140,
            clamp=True
        )

        # Probabilità per ogni cifra
        st.subheader("Probabilità delle classi")

        probabilities = prediction[0]

        st.bar_chart({
            str(i): float(probabilities[i])
            for i in range(10)
        })

        # Probabilità per ogni cifra
        st.subheader("Probabilità delle classi")

        probabilities = prediction[0] 
