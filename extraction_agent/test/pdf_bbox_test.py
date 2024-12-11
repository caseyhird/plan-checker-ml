from PIL import Image, ImageDraw
from extraction_agent.pdf_png_converter import PDFPNGConverter

def draw_bbox(image: Image.Image, bbox_proportions: list[float]):
    bbox = [
        int(bbox_proportions[0] * image.width),
        int(bbox_proportions[1] * image.height),
        int(bbox_proportions[2] * image.width),
        int(bbox_proportions[3] * image.height)
    ]
    draw = ImageDraw.Draw(image)
    draw.rectangle(bbox, outline='red', width=8)
    return image

if __name__ == "__main__":
    pdf_path = "./plans/60_Carmelita_plans.pdf"
    page_num = 1
    dpi_ratio = 300 / 72
    bboxs = [
        [0.25, 0.45, 0.55, 0.55],
        [0.22, 0.4, 0.6, 0.45],
        [0.05, 0.85, 0.3, 1.0],
        [0.7, 0.05, 0.9, 0.15]
        ]
    
    pdf_png_converter = PDFPNGConverter()
    image = pdf_png_converter._to_png_pil_image(pdf_path, page_num, dpi_ratio)
    image.save(f"extraction_agent/test/output/no_bbox.png")

    print(f"Image dimensions: width={image.width}, height={image.height}")
    for i, bbox in enumerate(bboxs):
        draw_bbox(image, bbox)
        image.save(f"extraction_agent/test/output/bbox_{i}.png")


