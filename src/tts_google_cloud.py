
from google.cloud import texttospeech


def synthesize_text(name, text):
    """Synthesizes speech from the input string of text."""

    # text = "Hello there."
    
    client = texttospeech.TextToSpeechClient.from_service_account_file("src/gcp_key.json")

    input_text = texttospeech.SynthesisInput(text=text)

    # Note: the voice can also be specified by name.
    # Names of voices can be retrieved with client.list_voices().
    voice = texttospeech.VoiceSelectionParams(
        language_code="es-ES",
        name="en-US-Chirp3-HD-Charon",
    )

    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3
    )

    response = client.synthesize_speech(
        input=input_text,
        voice=voice,
        audio_config=audio_config,
    )

    # The response's audio_content is binary.
    out_file= f"{name}.mp3"
    with open(out_file, "wb") as out:
        out.write(response.audio_content)
        print('Audio content written to file "output.mp3"')


from google.cloud import texttospeech
