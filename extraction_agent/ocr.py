from google.cloud.vision import ImageAnnotatorClient, Image, EntityAnnotation, BoundingPoly, Vertex
import base64
import logging
import json

class OCR:

    def get_text_elements(self, image_base64: str) -> list[EntityAnnotation]:
        elements = self._run_ocr(image_base64)
        # The first element is always a bounding box around the entire image, so we skip it
        elements = elements[1:]
        grouped_elements = self._group_ocr_elements(elements)
        return grouped_elements
    
    def _run_ocr(self, image_base64: str) -> list[EntityAnnotation]:
        try:    
            client = ImageAnnotatorClient()

            content = base64.b64decode(image_base64.split(",")[1])
            image = Image(content=content)

            response = client.text_detection(image=image)
            if response.error.message:
                raise Exception(f"Error extracting text from image: {response.error.message}")
            
            return response.text_annotations
            # response = client.document_text_detection(image=image)
            # document = response.full_text_annotation
        except Exception as e:
            print(f"Error extracting text from image: {e}")
            return "Error extracting text from image"

    def _group_ocr_elements(self, elements: list[EntityAnnotation], horiz_threshold=10, vert_threshold=15) -> list[EntityAnnotation]:
        def is_close(poly1: BoundingPoly, poly2: BoundingPoly) -> bool:
            """
            Check if two bounding_polys are close enough to be considered part of the same block.
            Supports separate horizontal, vertical, and total distance thresholds.
            """
            poly1_x_min = min(v.x for v in poly1.vertices)
            poly1_x_max = max(v.x for v in poly1.vertices)
            poly1_y_min = min(v.y for v in poly1.vertices)
            poly1_y_max = max(v.y for v in poly1.vertices)

            poly2_x_min = min(v.x for v in poly2.vertices)
            poly2_x_max = max(v.x for v in poly2.vertices)
            poly2_y_min = min(v.y for v in poly2.vertices)
            poly2_y_max = max(v.y for v in poly2.vertices)

            horiz_distance = max(0, poly2_x_min - poly1_x_max, poly1_x_min - poly2_x_max)
            vert_distance = max(0, poly2_y_min - poly1_y_max, poly1_y_min - poly2_y_max)
            

            return (
                (horiz_distance <= horiz_threshold and vert_distance == 0) or
                (vert_distance <= vert_threshold and horiz_distance == 0)
            )

        def combine_bounding_polys(polys: list[BoundingPoly]) -> BoundingPoly:
            """
            Combine multiple bounding_polys into one bounding_poly.
            """
            all_vertices = [v for poly in polys for v in poly.vertices]
            min_x = min(v.x for v in all_vertices)
            max_x = max(v.x for v in all_vertices)
            min_y = min(v.y for v in all_vertices)
            max_y = max(v.y for v in all_vertices)

            return BoundingPoly(
                vertices=[
                    Vertex(x=min_x, y=min_y),
                    Vertex(x=max_x, y=min_y),
                    Vertex(x=max_x, y=max_y),
                    Vertex(x=min_x, y=max_y)
                ]
            )

        def combine_descriptions(group: list[EntityAnnotation]) -> str:
            """
            Combine descriptions in a group based on their position (left-to-right, top-to-bottom).
            """
            # Sort elements by their vertical position (y), then by horizontal position (x)
            sorted_group = sorted(
                group,
                key=lambda el: (
                    min(v.y for v in el.bounding_poly.vertices),
                    min(v.x for v in el.bounding_poly.vertices)
                )
            )

            combined_text = []
            prev_poly = None

            for element in sorted_group:
                poly = element.bounding_poly
                poly_x_min = min(v.x for v in poly.vertices)
                poly_y_min = min(v.y for v in poly.vertices)

                if prev_poly:
                    # Determine if the element is on the same line or a new line
                    prev_x_max = max(v.x for v in prev_poly.vertices)
                    prev_y_max = max(v.y for v in prev_poly.vertices)

                    if poly_y_min > prev_y_max:  # New line
                        combined_text.append('\n')
                    elif poly_x_min > prev_x_max:  # Same line
                        combined_text.append(' ')

                combined_text.append(element.description)
                prev_poly = poly

            return ''.join(combined_text)

        logging.info(f"Grouping {len(elements)} OCR elements")

        grouped_elements = elements
        # Looping until we don't find any new groups to make
        # TODO: seems algorithmically inefficient, but nbd for now
        while True:
            elements = grouped_elements.copy()
            grouped_elements = []
            processed = [False] * len(elements)

            for i, element in enumerate(elements):
                if processed[i]:
                    continue
                
                current_group = [element]
                current_polys = [element.bounding_poly]
                processed[i] = True

                for j, other_element in enumerate(elements):
                    if processed[j] or i == j:
                        continue
                    
                    other_poly = other_element.bounding_poly
                    if any(is_close(poly, other_poly) for poly in current_polys):
                        current_group.append(other_element)
                        current_polys.append(other_poly)
                        processed[j] = True

                # Combine descriptions and bounding polys for the group
                combined_description = combine_descriptions(current_group)
                combined_poly = combine_bounding_polys(current_polys)
                grouped_elements.append(EntityAnnotation(
                    description=combined_description,
                    bounding_poly=combined_poly
                ))
            
            if len(grouped_elements) == len(elements):
                break

        logging.info(f"Grouped into {len(grouped_elements)} OCR elements")
        return elements
