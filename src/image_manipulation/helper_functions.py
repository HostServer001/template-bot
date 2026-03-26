from PIL import Image, ImageDraw


def make_zones(data):
    img = Image.open(f"saved_templates/{data['image_hash']}.jpg").convert("RGBA")

    for zone in data.get("text_zones", []):
        x = zone['x']
        y = zone['y']
        w = zone['w']
        h = zone['h']
        rotation = zone.get('rotation', 0)

        zone_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        zone_draw = ImageDraw.Draw(zone_layer)

        zone_draw.rectangle(
            [0, 0, w - 1, h - 1],
            outline="red",
            width=2
        )
        zone_draw.text(
            (4, 4),
            zone.get('name', f"Zone {zone.get('id', '?')}"),
            fill="red"
        )

        if rotation != 0:
            zone_layer = zone_layer.rotate(-rotation, expand=True)

        cx = x + w // 2
        cy = y + h // 2
        paste_x = cx - zone_layer.width // 2
        paste_y = cy - zone_layer.height // 2

        img.paste(zone_layer, (paste_x, paste_y), mask=zone_layer)

    return img.convert("RGB")