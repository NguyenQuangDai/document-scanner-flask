import cv2
import numpy as np
import base64
import io
from PIL import Image
from fpdf import FPDF

def order_points(pts):
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def decode_image(base64_string):
    encoded_data = base64_string.split(',')[1]
    nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
    return cv2.imdecode(nparr, cv2.IMREAD_COLOR)

def encode_image(img):
    _, buffer = cv2.imencode('.jpg', img)
    return 'data:image/jpeg;base64,' + base64.b64encode(buffer).decode('utf-8')

def process_document(img, block_size=21, c_val=15):
    
    if block_size % 2 == 0:
        block_size += 1

    h, w = img.shape[:2]

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    edged = cv2.Canny(blurred, 50, 180)

    dilated = cv2.dilate(edged, np.ones((3, 3), np.uint8), iterations=1)

    contours, _ = cv2.findContours(dilated.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]

    doc_cnt = None
    for c in contours:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4 and cv2.contourArea(c) > (h * w * 0.05):
            doc_cnt = approx
            break

    if doc_cnt is not None:
        pts = doc_cnt.reshape(4, 2)
        rect = order_points(pts)
        (tl, tr, br, bl) = rect

        widthA = np.linalg.norm(br - bl)
        widthB = np.linalg.norm(tr - tl)
        maxWidth = max(int(widthA), int(widthB))

        heightA = np.linalg.norm(tr - br)
        heightB = np.linalg.norm(tl - bl)
        maxHeight = max(int(heightA), int(heightB))

        dst = np.array([
            [0, 0],
            [maxWidth - 1, 0],
            [maxWidth - 1, maxHeight - 1],
            [0, maxHeight - 1]
        ], dtype="float32")

        M = cv2.getPerspectiveTransform(rect, dst)
        warped = cv2.warpPerspective(img, M, (maxWidth, maxHeight))
    else:
        warped = img

    warped_gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
    result = cv2.adaptiveThreshold(
        warped_gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        block_size, c_val
    )
    
    return result

def build_pdf(images_b64):
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    page_w, page_h = 210, 297

    for b64_str in images_b64:
        encoded_data = b64_str.split(',')[1]
        img_bytes = base64.b64decode(encoded_data)
        pil_img = Image.open(io.BytesIO(img_bytes)).convert('RGB')

        img_w, img_h = pil_img.size
        ratio = img_w / img_h
        render_w, render_h = page_w, page_w / ratio
        if render_h > page_h:
            render_h = page_h
            render_w = page_h * ratio

        img_buffer = io.BytesIO()
        pil_img.save(img_buffer, format='JPEG', quality=90)
        
        img_buffer.seek(0)

        pdf.add_page()
        x = (page_w - render_w) / 2
        y = (page_h - render_h) / 2
        pdf.image(img_buffer, x=x, y=y, w=render_w, h=render_h)

    pdf_buffer = io.BytesIO()
    pdf.output(pdf_buffer)
    pdf_buffer.seek(0)
    return pdf_buffer