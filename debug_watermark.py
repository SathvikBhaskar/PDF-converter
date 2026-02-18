
import fitz
import sys

try:
    doc = fitz.open()
    page = doc.new_page()
    
    text = "TEST WATERMARK"
    fontsize = 50
    fontname = "helv"
    
    # Try with morph for rotation
    try:
        # Create a matrix for 45 degree rotation
        import math
        angle = 45
        mat = fitz.Matrix(angle)
        
        # Center of rotation point
        p = fitz.Point(100, 100)
        
        # Apply matrix (maybe need to translate to point first?)
        # PyMuPDF morph usually works relative to insertion point.
        
        page.insert_text(
            p,
            text + " (morph)",
            fontsize=fontsize,
            fontname=fontname,
            color=(0.5, 0.5, 0.5),
            fill_opacity=0.3,
            rotate=0, # keep as 0, let morph handle it? No, morph is a parameter
            morph=(p, mat) # morph sequence: (fixpoint, matrix)
        )
        print("Success with morph")
    except Exception as e:
        print(f"Failed with morph: {str(e)}")
        
    # Try with rotate=0
    try:
        page.insert_text(
            (100, 300),
            text + " (0 deg)",
            fontsize=fontsize,
            fontname=fontname,
            color=(0.5, 0.5, 0.5),
            fill_opacity=0.3,
            rotate=0
        )
        print("Success with rotate=0")
    except Exception as e:
        print(f"Failed with rotate=0: {str(e)}")

    doc.close()
    
except Exception as e:
    print(f"General error: {str(e)}")
