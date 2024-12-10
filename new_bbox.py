import fitz  # PyMuPDF for PDF processing
from PIL import Image, ImageDraw
import base64
import io

def extract_text_blocks_with_bbox(pdf_path, page_num):
    """
    Extract text blocks from the first page of a PDF, draw bounding boxes, 
    and convert to base64.
    
    Args:
        pdf_path (str): Path to the input PDF file
    
    Returns:
        dict: Contains base64 encoded image and processing details
    """
    try:
        # Open the PDF
        doc = fitz.open(pdf_path)
        
        # Get the first page
        page = doc[page_num]
        
        # Render page to an image
        pix = page.get_pixmap(matrix=fitz.Matrix(300/72, 300/72))  # 300 DPI resolution
        
        # Convert to PIL Image
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        
        # Create a drawing context
        draw = ImageDraw.Draw(img)
        
        # Extract text blocks
        blocks = page.get_text("dict")["blocks"]
        
        # Draw bounding boxes for text blocks
        for block in blocks:
            if block["type"] == 0:  # Text block
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        # Get bounding box coordinates
                        bbox = span.get("origin") + [span.get("size")]
                        
                        # Scale coordinates to match the rendered image
                        x0 = int(bbox[0] * 300/72)
                        y0 = int(bbox[1] * 300/72)
                        x1 = int((bbox[0] + bbox[2]) * 300/72)
                        y1 = int((bbox[1] + bbox[3]) * 300/72)
                        
                        # Draw rectangle
                        draw.rectangle([x0, y0, x1, y1], outline="green", width=2)
        
        # Prepare image for base64 conversion
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        
        # Convert to base64
        img_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
        
        # Close the document
        doc.close()
        
        return {
            "base64_image": img_base64,
            "image_width": img.width,
            "image_height": img.height,
            "num_text_blocks": len([block for block in blocks if block["type"] == 0])
        }
        
    except Exception as e:
        return {
            "error": str(e)
        }

# Example usage
if __name__ == "__main__":
    pdf_path = "plans/5214_Diamond_Height_plans.pdf"  # Replace with your PDF path
    page_num = 5
    
    result = extract_text_blocks_with_bbox(pdf_path, page_num)
    
    # If you want to save the base64 image
    if "base64_image" in result:
        print(f"Image width: {result['image_width']}")
        print(f"Image height: {result['image_height']}")
        print(f"Number of text blocks: {result['num_text_blocks']}")
        
        # Optional: Save base64 to a file
        with open("output_base64.txt", "w") as f:
            f.write(result["base64_image"])
    else:
        print(f"Error: {result['error']}")