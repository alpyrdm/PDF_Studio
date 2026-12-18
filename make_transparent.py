from PIL import Image

# Open image and convert to RGBA
img = Image.open("logo_raw.png").convert("RGBA")
datas = img.getdata()

# Find background color (top-left corner pixel)
bg_r, bg_g, bg_b, _ = datas[0]

new_data = []
for item in datas:
    r, g, b, a = item
    # If pixel color is very close to top-left background black color, make transparent
    if abs(r - bg_r) < 15 and abs(g - bg_g) < 15 and abs(b - bg_b) < 15:
        new_data.append((255, 255, 255, 0))  # Transparent
    else:
        new_data.append(item)

img.putdata(new_data)
img.save("logo_transparent.png", "PNG")
print("Transparent logo saved successfully!")
