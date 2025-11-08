import streamlit as st
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import io
import piexif
from datetime import datetime

st.set_page_config(
    page_title="Photo Editor",
    page_icon="🖼️",
    layout="wide"
)

# Initialize session state
if 'image' not in st.session_state:
    st.session_state.image = None
if 'original_image' not in st.session_state:
    st.session_state.original_image = None
if 'exif_data' not in st.session_state:
    st.session_state.exif_data = None

def load_exif(image_bytes):
    """Load EXIF data from image bytes"""
    try:
        exif_dict = piexif.load(image_bytes)
        return exif_dict
    except:
        return {}

def save_image_with_exif(image, exif_dict, format='JPEG'):
    """Save image with EXIF data"""
    output = io.BytesIO()

    if exif_dict and format.upper() in ['JPEG', 'JPG']:
        try:
            exif_bytes = piexif.dump(exif_dict)
            image.save(output, format=format, exif=exif_bytes, quality=95)
        except:
            image.save(output, format=format, quality=95)
    else:
        if format.upper() in ['JPEG', 'JPG']:
            image.save(output, format=format, quality=95)
        else:
            image.save(output, format=format)

    output.seek(0)
    return output

def get_exif_value(exif_dict, ifd, tag):
    """Get EXIF value safely"""
    try:
        if ifd in exif_dict and tag in exif_dict[ifd]:
            value = exif_dict[ifd][tag]
            if isinstance(value, bytes):
                return value.decode('utf-8', errors='ignore')
            return value
    except:
        pass
    return ""

def set_exif_value(exif_dict, ifd, tag, value):
    """Set EXIF value safely"""
    if ifd not in exif_dict:
        exif_dict[ifd] = {}

    if isinstance(value, str):
        exif_dict[ifd][tag] = value.encode('utf-8')
    else:
        exif_dict[ifd][tag] = value

# Title
st.title("🖼️ Photo Editor")
st.markdown("Upload a photo to start editing with basic operations and EXIF metadata editing")

# Sidebar - File Upload
with st.sidebar:
    st.header("📁 Upload Image")
    uploaded_file = st.file_uploader(
        "Choose an image file",
        type=['png', 'jpg', 'jpeg', 'webp', 'bmp'],
        help="Upload a photo to edit"
    )

    if uploaded_file is not None:
        # Load image
        image_bytes = uploaded_file.read()
        image = Image.open(io.BytesIO(image_bytes))

        # Convert to RGB if needed
        if image.mode not in ('RGB', 'RGBA'):
            image = image.convert('RGB')

        # Store original
        if st.session_state.original_image is None or uploaded_file.name != getattr(st.session_state, 'last_uploaded', None):
            st.session_state.original_image = image.copy()
            st.session_state.image = image.copy()
            st.session_state.last_uploaded = uploaded_file.name

            # Load EXIF data
            st.session_state.exif_data = load_exif(image_bytes)

    st.divider()

    if st.session_state.image is not None:
        if st.button("🔄 Reset to Original", use_container_width=True):
            st.session_state.image = st.session_state.original_image.copy()
            st.rerun()

# Main content
if st.session_state.image is None:
    st.info("👆 Please upload an image from the sidebar to begin editing")
else:
    # Create tabs for different operations
    tab1, tab2, tab3 = st.tabs(["🎨 Basic Editing", "✂️ Transform", "📋 EXIF Metadata"])

    # Tab 1: Basic Editing
    with tab1:
        col1, col2 = st.columns([2, 1])

        with col2:
            st.subheader("Adjustments")

            # Brightness
            brightness = st.slider("Brightness", 0.0, 2.0, 1.0, 0.1)

            # Contrast
            contrast = st.slider("Contrast", 0.0, 2.0, 1.0, 0.1)

            # Saturation
            saturation = st.slider("Saturation", 0.0, 2.0, 1.0, 0.1)

            # Sharpness
            sharpness = st.slider("Sharpness", 0.0, 2.0, 1.0, 0.1)

            st.divider()

            # Filters
            st.subheader("Filters")
            filter_option = st.selectbox(
                "Apply Filter",
                ["None", "Grayscale", "Sepia", "Blur", "Sharpen", "Edge Enhance", "Emboss", "Contour"]
            )

            st.divider()

            if st.button("Apply Changes", use_container_width=True, type="primary"):
                # Apply enhancements
                img = st.session_state.image.copy()

                # Brightness
                if brightness != 1.0:
                    enhancer = ImageEnhance.Brightness(img)
                    img = enhancer.enhance(brightness)

                # Contrast
                if contrast != 1.0:
                    enhancer = ImageEnhance.Contrast(img)
                    img = enhancer.enhance(contrast)

                # Saturation
                if saturation != 1.0:
                    enhancer = ImageEnhance.Color(img)
                    img = enhancer.enhance(saturation)

                # Sharpness
                if sharpness != 1.0:
                    enhancer = ImageEnhance.Sharpness(img)
                    img = enhancer.enhance(sharpness)

                # Filters
                if filter_option == "Grayscale":
                    img = ImageOps.grayscale(img)
                    img = img.convert('RGB')
                elif filter_option == "Sepia":
                    img = ImageOps.grayscale(img)
                    img = img.convert('RGB')
                    # Apply sepia tone
                    pixels = img.load()
                    for i in range(img.width):
                        for j in range(img.height):
                            r, g, b = pixels[i, j]
                            tr = int(r * 0.393 + g * 0.769 + b * 0.189)
                            tg = int(r * 0.349 + g * 0.686 + b * 0.168)
                            tb = int(r * 0.272 + g * 0.534 + b * 0.131)
                            pixels[i, j] = (min(tr, 255), min(tg, 255), min(tb, 255))
                elif filter_option == "Blur":
                    img = img.filter(ImageFilter.BLUR)
                elif filter_option == "Sharpen":
                    img = img.filter(ImageFilter.SHARPEN)
                elif filter_option == "Edge Enhance":
                    img = img.filter(ImageFilter.EDGE_ENHANCE)
                elif filter_option == "Emboss":
                    img = img.filter(ImageFilter.EMBOSS)
                elif filter_option == "Contour":
                    img = img.filter(ImageFilter.CONTOUR)

                st.session_state.image = img
                st.rerun()

        with col1:
            st.subheader("Preview")
            st.image(st.session_state.image, use_container_width=True)
            st.caption(f"Size: {st.session_state.image.width} × {st.session_state.image.height} pixels")

    # Tab 2: Transform
    with tab2:
        col1, col2 = st.columns([2, 1])

        with col2:
            st.subheader("Transform Operations")

            # Rotation
            st.markdown("**Rotate**")
            rotation = st.selectbox(
                "Angle",
                [0, 90, 180, 270],
                key="rotation"
            )

            if st.button("Rotate", use_container_width=True):
                if rotation != 0:
                    img = st.session_state.image.rotate(-rotation, expand=True)
                    st.session_state.image = img
                    st.rerun()

            st.divider()

            # Flip
            st.markdown("**Flip**")
            col_h, col_v = st.columns(2)
            with col_h:
                if st.button("Flip Horizontal", use_container_width=True):
                    img = ImageOps.mirror(st.session_state.image)
                    st.session_state.image = img
                    st.rerun()
            with col_v:
                if st.button("Flip Vertical", use_container_width=True):
                    img = ImageOps.flip(st.session_state.image)
                    st.session_state.image = img
                    st.rerun()

            st.divider()

            # Resize
            st.markdown("**Resize**")
            current_width = st.session_state.image.width
            current_height = st.session_state.image.height

            resize_option = st.radio("Resize by:", ["Percentage", "Dimensions"], key="resize_opt")

            if resize_option == "Percentage":
                scale = st.slider("Scale %", 10, 200, 100, 5)
                new_width = int(current_width * scale / 100)
                new_height = int(current_height * scale / 100)
            else:
                new_width = st.number_input("Width (px)", 1, 10000, current_width)
                new_height = st.number_input("Height (px)", 1, 10000, current_height)

            if st.button("Resize", use_container_width=True):
                img = st.session_state.image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                st.session_state.image = img
                st.rerun()

            st.divider()

            # Crop
            st.markdown("**Crop**")
            crop_left = st.number_input("Left (px)", 0, current_width, 0)
            crop_top = st.number_input("Top (px)", 0, current_height, 0)
            crop_right = st.number_input("Right (px)", 0, current_width, current_width)
            crop_bottom = st.number_input("Bottom (px)", 0, current_height, current_height)

            if st.button("Crop", use_container_width=True):
                if crop_right > crop_left and crop_bottom > crop_top:
                    img = st.session_state.image.crop((crop_left, crop_top, crop_right, crop_bottom))
                    st.session_state.image = img
                    st.rerun()
                else:
                    st.error("Invalid crop dimensions")

        with col1:
            st.subheader("Preview")
            st.image(st.session_state.image, use_container_width=True)
            st.caption(f"Size: {st.session_state.image.width} × {st.session_state.image.height} pixels")

    # Tab 3: EXIF Metadata
    with tab3:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("Current EXIF Data")

            if st.session_state.exif_data:
                # Display existing EXIF data
                with st.expander("📷 Image Info (0th IFD)", expanded=True):
                    if "0th" in st.session_state.exif_data:
                        for tag, value in st.session_state.exif_data["0th"].items():
                            try:
                                tag_name = piexif.TAGS["Image"][tag]["name"]
                                if isinstance(value, bytes):
                                    value = value.decode('utf-8', errors='ignore')
                                st.text(f"{tag_name}: {value}")
                            except:
                                pass
                    else:
                        st.info("No image info found")

                with st.expander("📸 EXIF Info", expanded=False):
                    if "Exif" in st.session_state.exif_data:
                        for tag, value in st.session_state.exif_data["Exif"].items():
                            try:
                                tag_name = piexif.TAGS["Exif"][tag]["name"]
                                if isinstance(value, bytes):
                                    value = value.decode('utf-8', errors='ignore')
                                st.text(f"{tag_name}: {value}")
                            except:
                                pass
                    else:
                        st.info("No EXIF info found")

                with st.expander("🌍 GPS Info", expanded=False):
                    if "GPS" in st.session_state.exif_data:
                        for tag, value in st.session_state.exif_data["GPS"].items():
                            try:
                                tag_name = piexif.TAGS["GPS"][tag]["name"]
                                st.text(f"{tag_name}: {value}")
                            except:
                                pass
                    else:
                        st.info("No GPS info found")
            else:
                st.info("No EXIF data available for this image")

        with col2:
            st.subheader("Edit EXIF Metadata")

            # Ensure EXIF dict exists
            if not st.session_state.exif_data:
                st.session_state.exif_data = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}}

            # Common EXIF fields to edit
            st.markdown("**Image Information**")

            artist = st.text_input(
                "Artist/Author",
                value=get_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.Artist)
            )

            copyright_text = st.text_input(
                "Copyright",
                value=get_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.Copyright)
            )

            image_description = st.text_area(
                "Image Description",
                value=get_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.ImageDescription),
                height=100
            )

            software = st.text_input(
                "Software",
                value=get_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.Software) or "Photo Editor App"
            )

            st.divider()

            st.markdown("**EXIF Information**")

            user_comment = st.text_area(
                "User Comment",
                value=get_exif_value(st.session_state.exif_data, "Exif", piexif.ExifIFD.UserComment),
                height=100
            )

            st.divider()

            if st.button("💾 Save EXIF Changes", use_container_width=True, type="primary"):
                # Update EXIF data
                if artist:
                    set_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.Artist, artist)

                if copyright_text:
                    set_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.Copyright, copyright_text)

                if image_description:
                    set_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.ImageDescription, image_description)

                if software:
                    set_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.Software, software)

                if user_comment:
                    set_exif_value(st.session_state.exif_data, "Exif", piexif.ExifIFD.UserComment, user_comment)

                # Update DateTime
                now = datetime.now().strftime("%Y:%m:%d %H:%M:%S")
                set_exif_value(st.session_state.exif_data, "0th", piexif.ImageIFD.DateTime, now)

                st.success("✅ EXIF metadata updated successfully!")

    # Download section
    st.divider()
    st.subheader("💾 Download Edited Image")

    col1, col2, col3 = st.columns(3)

    with col1:
        output_format = st.selectbox("Format", ["JPEG", "PNG", "WEBP"])

    with col2:
        output_filename = st.text_input("Filename", "edited_image")

    with col3:
        st.write("")  # Spacing
        st.write("")  # Spacing

    # Generate download button
    img_buffer = save_image_with_exif(
        st.session_state.image,
        st.session_state.exif_data,
        output_format
    )

    file_extension = output_format.lower()
    mime_type = f"image/{file_extension}"

    st.download_button(
        label=f"📥 Download as {output_format}",
        data=img_buffer,
        file_name=f"{output_filename}.{file_extension}",
        mime=mime_type,
        use_container_width=True,
        type="primary"
    )
