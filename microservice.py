# backend/app.py
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware # NEW IMPORT
from typing import List
import vobject
import qrcode
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import random

# --- Pydantic Models for Request Body Validation ---

class Contact(BaseModel):
    name: str = Field(..., description="First name of the contact")
    surname1: str = Field(..., description="First surname of the contact")
    surname2: str = Field(..., description="Second surname of the contact")
    email: str = Field(..., description="Email address of the contact")
    phone: str = Field(..., description="Phone number of the contact (E.164 format recommended)")

# --- FastAPI App Initialization ---

app = FastAPI(
    title="Contact Manager Backend",
    description="Microservice for generating VCF files and VCard images.",
    version="1.0.0"
)

# --- CORS Configuration (NEW) ---
origins = [
    "http://localhost:8080",  # Your frontend's origin
    "http://127.0.0.1:8080", # Alternative localhost address
    # Add your production frontend URL here when deployed
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins, # List of origins that are allowed to make cross-origin requests
    allow_credentials=True, # Allow cookies/authentication headers to be included in requests
    allow_methods=["*"],    # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],    # Allow all headers
)

# --- Helper Function: Generate VCard Content ---

# backend/app.py (Updated: Only the helper function)

def generate_vcard_content(contact: Contact) -> str:
    """Generates a VCard 3.0 string for a single contact."""
    try:
        # Create a vobject VCard object
        vcard = vobject.base.Component(u'vcard')
        vcard.add('version')
        vcard.version.value = '3.0'

        # Full Name (FN)
        full_name = f"{contact.name} {contact.surname1} {contact.surname2}"
        vcard.add('fn')
        vcard.fn.value = full_name
        
        # N: family name(s), given name(s), additional name(s), honorific prefixes, and honorific suffixes
        # CORRECTED LINE: Set 'n' value using a simple list/tuple of components.
        # This is the standard, version-independent way.
        vcard.add('n')
        vcard.n.value = [
            contact.surname1, 
            contact.name, 
            contact.surname2, # often treated as an additional name
            '', 
            ''
        ] 
        # The components should be: [Family Name(s), Given Name(s), Additional Name(s), Prefixes, Suffixes]
        # VObject handles the internal representation (semicolon separation) correctly.

        # Email
        vcard.add('email')
        vcard.email.value = contact.email
        vcard.email.params['type'] = ['INTERNET']

        # Phone
        vcard.add('tel')
        vcard.tel.value = contact.phone
        vcard.tel.params['type'] = ['WORK', 'CELL'] # Example types

        return vcard.serialize()
    except Exception as e:
        print(f"Error generating VCard content: {e}")
        # Re-raising a more specific exception for debugging in the app layer
        raise RuntimeError(f"VObject generation failed: {e}")
    

# --- 1. Endpoint: /generate-vcard (Image/QR Code) ---

@app.post("/generate-vcard", response_class=Response, tags=["VCard Generation"])
async def generate_vcard_image(contact: Contact):
    """
    Generates a vertical VCard image that includes the contact information 
    and a QR code containing the full VCard data.
    """
    try:
        # 1. Generate VCard content (text)
        vcard_content = generate_vcard_content(contact)
        
        # 2. Generate QR Code image
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(vcard_content)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

        # 3. Create a composite image (VCard design)
        
        # Determine image dimensions
        img_width = 800
        # Calculate needed height (approx 150 for header + 50 for lines + QR size + 100 for footer)
        qr_size = qr_img.size[0]
        img_height = 50 + 150 + 50 + qr_size + 100 
        
        # Create a blank white image
        img = Image.new('RGB', (img_width, img_height), color = 'white')
        draw = ImageDraw.Draw(img)

        # Basic font setup (using default if no specific font file is available)
        try:
            # Attempt to use a common system font, otherwise fall back to default
            # Note: In a containerized environment, you might need to install fonts or package one.
            font_title = ImageFont.truetype("Arial.ttf", 40)
            font_body = ImageFont.truetype("Arial.ttf", 24)
        except IOError:
            font_title = ImageFont.load_default()
            font_body = ImageFont.load_default()
        
        # --- Drawing elements ---
        
        margin = 50
        y_cursor = 50
        
        # Header/Title
        title_text = "VCard Contact"
        draw.text((margin, y_cursor), title_text, fill=(0, 0, 0), font=font_title)
        y_cursor += 50
        
        # Separator Line
        draw.line([(margin, y_cursor), (img_width - margin, y_cursor)], fill=(0, 0, 0), width=2)
        y_cursor += 30

        # Contact Details
        contact_lines = [
            f"Name: {contact.name} {contact.surname1} {contact.surname2}",
            f"Email: {contact.email}",
            f"Phone: {contact.phone}",
            # Additional extracted info (example: domain and country code)
            f"Domain: @{contact.email.split('@')[-1]}",
            f"Country Code (Extracted): {contact.phone.split(' ')[0]}",
        ]
        
        for line in contact_lines:
            draw.text((margin, y_cursor), line, fill=(50, 50, 50), font=font_body)
            y_cursor += 30
            
        y_cursor += 30
        
        # Place QR Code
        qr_x = (img_width - qr_size) // 2 # Center the QR code
        img.paste(qr_img, (qr_x, y_cursor))
        y_cursor += qr_size
        
        # Footer
        y_cursor += 20
        footer_text = "Scan the QR code to save this contact!"
        draw.text((margin, y_cursor), footer_text, fill=(0, 0, 0), font=font_body)

        # 4. Save image to buffer and return
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        return Response(content=buffer.getvalue(), media_type="image/png")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating VCard image: {e}")

# --- 2. Endpoint: /generate-vcf (VCF File) ---

@app.post("/generate-vcf", response_class=Response, tags=["VCF Generation"])
async def generate_vcf_file(contacts: List[Contact]):
    """
    Generates a .vcf file containing a group of contacts.
    """
    if not contacts:
        raise HTTPException(status_code=400, detail="Contact list cannot be empty.")
        
    try:
        vcf_content = ""
        # The vobject library can create an iterable of individual VCards
        for contact in contacts:
            vcf_content += generate_vcard_content(contact) + "\n"

        # Return the VCF content as a downloadable file
        return Response(
            content=vcf_content, 
            media_type="text/vcard", 
            headers={"Content-Disposition": "attachment; filename=contacts.vcf"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating VCF file: {e}")

# --- 3. Endpoint: /healthcheck ---

@app.get("/healthcheck", tags=["Health"])
def healthcheck():
    """
    Standard health check endpoint.
    """
    return {"status": "ok", "message": "Backend is up and running"}

# Note: The application will typically be run using 'uvicorn app:app --host 0.0.0.0 --port 8000'
# or a similar command in the Docker container.