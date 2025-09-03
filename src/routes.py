from flask import Blueprint, request, jsonify
from src.pdf_utils import process_pdf, get_chunk
import os

routes = Blueprint("routes", __name__)
UPLOAD_FOLDER= "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@routes.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")
    if not file:
        return {"error": "No file was uploaded"}, 400
    
    
    name = file.filename
    route = os.path.join(UPLOAD_FOLDER, name)
    
    # Save the uploaded file
    file.save(route)

    # Pass the **path** to process_pdf, not the filename
    process_pdf(name, route, True)

    return {"message": f"{name} was processed successfully."}, 200


# @routes.route("/read/<doc_id>", methods=["GET"])
# def read(doc_id):
    
#     chunk = int(request.args.get("chunk",0))
#     if chunk:
#         text = get_chunk(doc_id, chunk)
#     else: 
#         text = get_chunk(doc_id, 800)    
        
#     if text:
#         return jsonify({"text": text})
#     return jsonify({"error": "Fragment was not found"}), 404




