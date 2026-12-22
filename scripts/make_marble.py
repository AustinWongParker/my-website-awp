"""Write marble textures for the home page bubbles: static/img/marble-dark.svg and marble-light.svg.

Usage: python scripts/make_marble.py static/img

Fractal noise drawn as thin contour lines gives veins that wander like real stone.
Everything is inside the SVG file, so the site still loads nothing from outside.
"""
import sys
from pathlib import Path

out = Path(sys.argv[1])
W, H = 1200, 720


def vein_table(steps, peaks, width=1):
    """A transfer table that is 0 except for narrow peaks: one thin contour line per peak."""
    t = [0.0] * steps
    for p, strength in peaks:
        i = round(p * (steps - 1))
        t[i] = strength
        for k in range(1, width + 1):
            for j in (i - k, i + k):
                if 0 <= j < steps:
                    t[j] = max(t[j], strength * (1 - k / (width + 1)) * 0.5)
    return " ".join(f"{v:.2f}".rstrip("0").rstrip(".") or "0" for v in t)


def svg(base, cloud, vein, vein_op, fine_op, cloud_op):
    main = "1 0.6 0.2 " + "0 " * 30
    fine = "1 0.3 " + "0 " * 36
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <filter id="cloud" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.0035 0.006" numOctaves="4" seed="11"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 1.6 0 -0.55"/>
    <feComponentTransfer><feFuncA type="linear" slope="{cloud_op}"/></feComponentTransfer>
    <feComposite in="SourceGraphic" operator="in"/>
  </filter>
  <filter id="veins" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="3" seed="9" result="warp"/>
    <feTurbulence type="turbulence" baseFrequency="0.0016 0.0045" numOctaves="1" seed="4"/>
    <feDisplacementMap in2="warp" scale="55" xChannelSelector="R" yChannelSelector="G"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/>
    <feComponentTransfer><feFuncA type="table" tableValues="{main}"/></feComponentTransfer>
    <feGaussianBlur stdDeviation="0.5"/>
    <feComponentTransfer><feFuncA type="linear" slope="{vein_op}"/></feComponentTransfer>
    <feComposite in="SourceGraphic" operator="in"/>
  </filter>
  <filter id="fine" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="31" result="warp"/>
    <feTurbulence type="turbulence" baseFrequency="0.004 0.009" numOctaves="1" seed="23"/>
    <feDisplacementMap in2="warp" scale="30" xChannelSelector="R" yChannelSelector="G"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/>
    <feComponentTransfer><feFuncA type="table" tableValues="{fine}"/></feComponentTransfer>
    <feComponentTransfer><feFuncA type="linear" slope="{fine_op}"/></feComponentTransfer>
    <feComposite in="SourceGraphic" operator="in"/>
  </filter>
  <rect width="100%" height="100%" fill="{base}"/>
  <g transform="rotate(-28 {W/2} {H/2})">
    <rect x="-600" y="-600" width="{W+1200}" height="{H+1200}" fill="{cloud}" filter="url(#cloud)"/>
    <rect x="-600" y="-600" width="{W+1200}" height="{H+1200}" fill="{vein}" filter="url(#fine)"/>
    <rect x="-600" y="-600" width="{W+1200}" height="{H+1200}" fill="{vein}" filter="url(#veins)"/>
  </g>
</svg>
'''


(out / "marble-dark.svg").write_text(svg("#1f3a2f", "#2c473b", "#dfe8e2", 0.26, 0.12, 0.7), "utf-8")
(out / "marble-light.svg").write_text(svg("#f6f4ec", "#e6e3d7", "#7d887c", 0.3, 0.14, 0.7), "utf-8")
