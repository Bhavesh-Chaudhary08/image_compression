import streamlit as st
import heapq
from collections import defaultdict
from PIL import Image
import io

# Huffman Tree Node
class Node:
    def __init__(self, freq, symbol, left=None, right=None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq

# Build Huffman Tree    
def build_huffman_tree(frequency):
    heap = [Node(freq, char) for char, freq in frequency.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = Node(left.freq + right.freq, left.symbol + right.symbol, left, right)
        heapq.heappush(heap, merged)

    return heap[0]

# Generate Huffman codes
def generate_codes(node, prefix="", codebook=None):
    if codebook is None:
        codebook = {}
    if node:
        if not node.left and not node.right:
            codebook[node.symbol] = prefix
        generate_codes(node.left, prefix + "0", codebook)
        generate_codes(node.right, prefix + "1", codebook)
    return codebook

# Compress image
def huffman_compress(image_bytes):
    frequency = defaultdict(int)
    for pixel in image_bytes:
        frequency[pixel] += 1
    root = build_huffman_tree(frequency)
    codebook = generate_codes(root)
    compressed_bits = "".join(codebook[pixel] for pixel in image_bytes)
    return compressed_bits, codebook, root

# Decompress image
def huffman_decompress(compressed_bits, root, size):
    node = root
    decoded_pixels = []

    for bit in compressed_bits:
        node = node.left if bit == '0' else node.right
        if not node.left and not node.right:
            decoded_pixels.append(node.symbol)
            node = root
        if len(decoded_pixels) == size:
            break

    return decoded_pixels

# Streamlit
st.title(" Huffman Image Compression")

uploaded_file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg"])

if uploaded_file:
    original = Image.open(uploaded_file)
    image = original.convert("L")  # convert to grayscale
    image_bytes = list(image.getdata())
    width, height = image.size

    compressed_bits, codebook, root = huffman_compress(image_bytes)

    compressed_size = len(compressed_bits)
    original_size = len(image_bytes) * 8
    compression_ratio = round((1 - compressed_size / original_size) * 100, 2)

    # Side-by-side columns
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("###  Uploaded Image")
        st.image(original, caption="Original Image", use_container_width=True)

    with col2:
        st.markdown("###  Compression Results")
        st.write(f"**Original Size:** {original_size} bits")
        st.write(f"**Compressed Size:** {compressed_size} bits")
        st.write(f"**Compression Ratio:** {compression_ratio} %")

        with st.expander(" Show Huffman Codebook"):
            st.json(codebook)


        # Reconstruct  image
        decompressed_pixels = huffman_decompress(compressed_bits, root, len(image_bytes))
        decompressed_image = Image.new("L", (width, height))
        decompressed_image.putdata(decompressed_pixels)

        img_buffer = io.BytesIO()
        decompressed_image.save(img_buffer, format="JPEG")
        img_bytes = img_buffer.getvalue()

        st.download_button(
            label="Download compressed Image",
            data=img_bytes,
            file_name="compressed.png",
            mime="image/png"
        )
