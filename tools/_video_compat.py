"""Rendering shims shared by tools/make_video.py and tools/make_cartoon.py: SVG rasterising (cairosvg when present, resvg otherwise),
the bundled ffmpeg, and font lookup that works on macOS and Linux."""
import io, os
from PIL import ImageFont

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG = "ffmpeg"


class _SvgRaster:
    @staticmethod
    def svg2png(bytestring=None, url=None, output_width=None, output_height=None):
        try:
            import cairosvg
            return cairosvg.svg2png(bytestring=bytestring, url=url, output_width=output_width, output_height=output_height)
        except ImportError:
            import resvg_py
            if isinstance(bytestring, bytes):
                bytestring = bytestring.decode()
            if bytestring:
                bytestring = bytestring.replace('font-family="Inter"', 'font-family="Helvetica Neue, Arial"').replace('font-family="Menlo"', 'font-family="Menlo, monospace"')
            kw = dict(width=output_width, height=output_height, font_family="Helvetica Neue", monospace_family="Menlo", sans_serif_family="Helvetica Neue")
            if url:
                return bytes(resvg_py.svg_to_bytes(svg_path=url, **kw))
            return bytes(resvg_py.svg_to_bytes(svg_string=bytestring.decode() if isinstance(bytestring, bytes) else bytestring, **kw))


cairosvg = _SvgRaster()

_LINUX = "/usr/share/fonts/opentype/inter/"
_MAC = {"Regular": "/System/Library/Fonts/Supplemental/Arial.ttf", "Bold": "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "Black": "/System/Library/Fonts/Supplemental/Arial Black.ttf"}


def F(name, size):
    """Inter weight name (e.g. Inter-ExtraBold.otf) -> a font that exists on this machine."""
    if os.path.exists(_LINUX + name):
        return ImageFont.truetype(_LINUX + name, size)
    w = name.replace("Inter-", "").replace(".otf", "")
    key = "Black" if w in ("ExtraBold", "Black") else "Bold" if w in ("Bold", "SemiBold") else "Regular"
    return ImageFont.truetype(_MAC[key], size)


def MONO(size):
    for p, idx in (("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 0), ("/System/Library/Fonts/Menlo.ttc", 1)):
        if os.path.exists(p):
            return ImageFont.truetype(p, size, index=idx)
    return ImageFont.load_default()
