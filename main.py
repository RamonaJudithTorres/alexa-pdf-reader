from src.tts_google_cloud import synthesize_text
from flask import Flask
from src.routes import routes

def main():
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
    app.register_blueprint(routes)
    app.run(debug=True)

if __name__ == "__main__":
    main()

    # text = "Hello Ramona, this is your first synthesized audio with Google Cloud!"
    # output_file = tts.synthesize(text, "hello.mp3")
    # print(f"✅ Audio saved at {output_file}")

# if __name__ == "__main__":
#     main()
