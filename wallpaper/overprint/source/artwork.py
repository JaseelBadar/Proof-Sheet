"""Draw the original full-bleed chronograph print as editable SVG."""

from math import cos, pi, sin
from pathlib import Path
import sys

W, H = 1179, 2556
INK = "#19143C"
BLUE = "#342593"
ULTRA = "#5744D8"
ICE = "#83DED8"
LIME = "#D9FA43"
CORAL = "#F96745"
PINK = "#DA5C99"
PAPER = "#FFF3DC"


def pt(cx, cy, radius, theta):
    return cx + radius * cos(theta), cy + radius * sin(theta)


def point(x, y):
    return f"{x:.2f},{y:.2f}"


def stroke(d, color, width=2, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" {extra}/>'


def shape(d, color, extra=""):
    return f'<path d="{d}" fill="{color}" {extra}/>'


def circle(x, y, r, color, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" {extra}/>'


def ring(x, y, r, color, width):
    return circle(x, y, r, "none", f'stroke="{color}" stroke-width="{width}"')


def arc(x, y, r, start, finish, color, width):
    a, b = [point(*pt(x, y, r, angle * pi / 180)) for angle in (start, finish)]
    return stroke(f"M{a} A{r},{r} 0 {int(abs(finish-start)>180)} 1 {b}", color, width)


def gear_path(x, y, r, teeth, rotation=0):
    points = []
    for tooth in range(teeth):
        for phase, inset in ((0, .93), (.15, .93), (.27, 1), (.64, 1), (.78, .93), (.94, .93)):
            angle = rotation + (tooth + phase) * 2 * pi / teeth
            points.append(point(*pt(x, y, r * inset, angle)))
    return "M" + " L".join(points) + "Z"


def etch_ticks(x, y, r, count, color):
    parts = []
    for i in range(count):
        a = i * 2 * pi / count
        big = i % 6 == 0
        p = point(*pt(x, y, r, a))
        q = point(*pt(x, y, r - (19 if big else 7), a))
        parts.append(stroke(f"M{p} L{q}", color, 2.8 if big else 1.65))
    return "".join(parts)


def screw(x, y, size, plate, slot, angle):
    return "".join((
        circle(x + 2, y + 3, size, INK),
        circle(x, y, size, plate),
        ring(x, y, size * .76, slot, 1),
        f'<g transform="rotate({angle} {x} {y})">{stroke(f"M{x-size*.53},{y} h{size*1.06}", slot, size*.17)}</g>',
    ))


def gear(x, y, r, teeth, palette, rotation=0, screened=True):
    base, bevel, highlight, well, tick = palette
    rim = gear_path(x, y, r, teeth, rotation)
    index = f"gear-{int(x)}-{int(y)}"
    parts = [f'<defs><clipPath id="{index}"><path d="{rim}"/></clipPath></defs>',
             f'<g transform="translate(6 13)">{shape(rim, INK)}</g>',
             shape(rim, base),
             shape(rim, "none", f'stroke="{bevel}" stroke-width="3"'),
             f'<g clip-path="url(#{index})">{shape(f"M{x-r},{y-r}h{r*2}v{r*2}h{-r*2}z", "url(#ink-screen)", "opacity='.63'")}</g>'
             if screened else ""]
    for f, outline, width in ((.905, bevel, 7), (.885, highlight, 2), (.844, well, 33),
                               (.800, tick, 1.5), (.761, highlight, 3)):
        parts.append(ring(x, y, r * f, outline, width))
    parts.append(etch_ticks(x, y, r * .86, 72, tick))
    parts.append(circle(x, y, r * .746, well))
    for i in range(5):
        start = rotation + i * 2 * pi / 5
        seg = 2 * pi / 5
        a, b = point(*pt(x, y, r * .713, start + .08)), point(*pt(x, y, r * .713, start + seg - .13))
        c, d = point(*pt(x, y, r * .267, start + seg - .28)), point(*pt(x, y, r * .267, start + .29))
        pocket = f"M{a} A{r*.713:.2f},{r*.713:.2f} 0 0 1 {b} Q{point(*pt(x,y,r*.44,start+seg-.55))} {c} A{r*.267:.2f},{r*.267:.2f} 0 0 0 {d} Q{point(*pt(x,y,r*.46,start+.36))} {a}Z"
        parts.append(shape(pocket, base, f'stroke="{bevel}" stroke-width="2.3"'))
        # Rulings remain engraved into the web. The spacings widen toward the rim.
        for k in (.345, .395, .465, .55, .655):
            p = point(*pt(x, y, r * k, start + .24))
            q = point(*pt(x, y, r * k, start + seg - .30))
            parts.append(stroke(f"M{p} A{r*k:.2f},{r*k:.2f} 0 0 1 {q}", tick, 1.3))
        bx, by = pt(x, y, r * .625, start + .025)
        parts.append(screw(round(bx, 2), round(by, 2), max(7, r * .024), highlight, well, i * 26 - 21))
    parts.extend((circle(x, y, r * .248, bevel), ring(x, y, r * .215, highlight, 3),
                  circle(x, y, r * .187, well), ring(x, y, r * .155, tick, 2),
                  circle(x, y, r * .112, base)))
    for i in range(3):
        hx, hy = pt(x, y, r * .193, i * 2 * pi / 3)
        parts.append(screw(round(hx, 2), round(hy, 2), max(5, r * .026), tick, well, 30 + i * 62))
    return "".join(parts)


def spring(x, y, start_radius, turns, separation, rotation, color, width, companion=None):
    segments = round(180 * turns)
    path = ["M" + point(*pt(x, y, start_radius, rotation))]
    for i in range(1, segments + 1):
        phase = i / segments
        angle = rotation + 2 * pi * phase * turns
        radius = start_radius + separation * turns * phase
        path.append("L" + point(*pt(x, y, radius, angle)))
    d = " ".join(path)
    if companion is None:
        return stroke(d, color, width)
    return stroke(d, companion, width + 10, 'stroke-linejoin="round"') + stroke(d, color, width, 'stroke-linejoin="round"')


def calibration_edge(x, y, end, color):
    marks = [stroke(f"M{x},{y} h{end-x}", color, 1.25)]
    for pos in range(x + 10, end, 14):
        length = 13 if (pos - x - 10) % 70 == 0 else 6
        marks.append(stroke(f"M{pos},{y} v{length}", color, 1.5))
    return "".join(marks)


def escapement():
    """An eccentric winding arm with inset slots and mechanical anchors."""
    web = ("M-30,957 C89,939 139,887 192,835 C252,776 324,735 421,735 "
           "L573,747 Q631,748 664,786 L707,839 L669,867 "
           "Q628,813 590,810 L411,792 C321,789 263,822 209,875 "
           "C136,947 70,1005 -30,1012Z")
    layers = [
        f'<g transform="translate(5 10)">{shape(web, "#2b1d69")}</g>',
        shape(web, "#4d3e9e", 'stroke="#7461c0" stroke-width="2.5"'),
        stroke("M-23,975 C83,958 153,908 202,855 C266,795 322,762 397,758 L562,767 Q609,769 642,806",
               "#8975cd", 4),
        stroke("M-28,982 C83,967 155,913 205,860 C266,803 322,769 397,766 L562,775 Q609,776 637,806",
               "#302567", 8),
    ]
    for x, y, angle in ((127, 915, -38), (242, 815, -33), (354, 770, -10), (502, 778, 5), (600, 796, 32)):
        layers.append(screw(x, y, 10, "#9B8BD3", "#3b2b83", angle))
    layers.extend((ring(665, 839, 30, "#2c215e", 11), ring(665, 839, 26, "#9c86d6", 3),
                   circle(665, 839, 15, "#3e2c86"), ring(665, 839, 8, "#7767ba", 2)))
    return "".join(layers)


def artwork():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
    <defs>
      <pattern id="ink-screen" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(33)">
        <circle cx="2" cy="2" r="1.65" fill="{INK}"/><circle cx="7.5" cy="7.5" r="1.65" fill="{INK}"/>
      </pattern>
      <pattern id="separated-dots" width="13" height="13" patternUnits="userSpaceOnUse" patternTransform="rotate(-23)">
        <circle cx="3" cy="3" r="1.18" fill="{PAPER}"/><circle cx="9.5" cy="9.5" r="1.18" fill="{PAPER}"/>
      </pattern>
      <pattern id="ruled" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(31)">
        <path d="M0,0V9" stroke="{INK}" stroke-width="2"/>
      </pattern>
      <pattern id="crosspoints" width="38" height="38" patternUnits="userSpaceOnUse" patternTransform="rotate(-11)">
        <path d="M12,19h14 M19,12v14" stroke="#8c81dc" stroke-width="1.4"/>
      </pattern>
      <linearGradient id="storm" x2="1" y2=".85" gradientUnits="objectBoundingBox">
        <stop offset="0" stop-color="#4834AF"/><stop offset=".64" stop-color="#342679"/><stop offset="1" stop-color="#5142B7"/>
      </linearGradient>
      <linearGradient id="lower" x2=".83" y2=".57">
        <stop offset="0" stop-color="{LIME}"/><stop offset=".52" stop-color="#F3EE6A"/><stop offset="1" stop-color="{CORAL}"/>
      </linearGradient>
      <clipPath id="live"><path d="M0,667L1179,486V1530L0,1386Z"/></clipPath>
      <clipPath id="lower-body"><path d="M0,1799L1179,1652V2556H0Z"/></clipPath>
    </defs>
    <rect width="1179" height="2556" fill="url(#storm)"/>
    <path d="M-120,90L1180,-40V503L0,1112Z" fill="{CORAL}"/>
    <path d="M-140,223L1210,476L1200,684L0,366Z" fill="{PINK}"/>
    <path d="M0,0H1180V733L0,899Z" fill="url(#ink-screen)" opacity=".55"/>
    <path d="M1200,344L0,975V1128L1200,481Z" fill="{LIME}"/>
    <path d="M1200,396L0,1014V1064L1200,426Z" fill="url(#ruled)"/>
    {gear(826, 240, 605, 72, (INK, CORAL, LIME, BLUE, ICE), .06)}
    {arc(826,240,597,7,137,CORAL,8)}
    {arc(826,240,529,19,117,ICE,4)}
    <path d="M0,667L1179,486V1530L0,1386Z" fill="url(#storm)"/>
    <path d="M0,667L1179,486V1530L0,1386Z" fill="url(#crosspoints)" opacity=".64"/>
    <g clip-path="url(#live)">
      <path d="M-50,1162Q213,967 342,771T1024,465L1213,393L1227,669Q698,618 507,1049T-68,1346Z" fill="#583EA7"/>
      <path d="M-50,1190Q213,995 342,797T1024,494L1213,421" fill="none" stroke="#7455C8" stroke-width="3"/>
      {gear(960, 1064, 481, 58, ("#3a2988", "#654fac", "#7261bf", "#291b68", "#7664bb"), .11)}
      {spring(960,1064,83,2.55,78,.14,"#6c59c2",2.4)}
      {arc(960,1064,450,97,232,"#7763cd",3.4)}
      {arc(960,1064,464,198,254,"#6556ae",5)}
      {arc(960,1064,464,262,285,ICE,5)}
      {arc(960,1064,437,149,197,"#8769d8",5.4)}
      {gear(79,1182,249,39,("#6342ac","#7c5ec5","#aa8fc8","#362478","#8d72bf"),-.07)}
      {arc(79,1182,231,251,399,CORAL,9)}
      <path d="M-40,794 L242,699 L276,748 L-57,870 Z" fill="{CORAL}"/>
      <path d="M-40,794 L242,699 L276,748 L-57,870 Z" fill="url(#ink-screen)"/>
      <path d="M-23,743L221,667L230,678L-23,757Z" fill="{LIME}"/>
      <path d="M905,587L1179,512V575L937,643Z" fill="{LIME}"/>
      <path d="M899,619L1188,532" fill="none" stroke="{ICE}" stroke-width="6"/>
      <path d="M-4,1314C312,1106 631,734 1185,790" fill="none" stroke="#7556bc" stroke-width="4"/>
      <path d="M-4,1336C312,1128 631,756 1185,812" fill="none" stroke="#7a62ca" stroke-width="2"/>
      <path d="M-4,1350C312,1142 631,770 1185,826" fill="none" stroke="#694ba8" stroke-width="8"/>
      <path d="M1150,1108L1040,1331L898,1452" fill="none" stroke="{CORAL}" stroke-width="15"/>
      {escapement()}
      <path d="M696,844L760,872L806,870" fill="none" stroke="#8a75c4" stroke-width="3"/>
      <path d="M-22,1035L129,974L154,951" fill="none" stroke="{CORAL}" stroke-width="4"/>
    </g>
    <path d="M-90,1387L1224,1315L1188,1752L-7,1910Z" fill="{INK}"/>
    <path d="M-90,1387L1224,1315L1188,1752L-7,1910Z" fill="url(#separated-dots)" opacity=".16"/>
    <path d="M-50,1386L1214,1323" fill="none" stroke="#9585ea" stroke-width="3"/>
    <path d="M-20,1401L1214,1340" fill="none" stroke="#6254af" stroke-width="3"/>
    <path d="M0,1532L165,1522L94,1679L0,1643Z" fill="{CORAL}"/>
    <path d="M0,1532L165,1522L94,1679L0,1643Z" fill="url(#ruled)" opacity=".66"/>
    <path d="M1000,1414L1179,1402V1609L1074,1629Z" fill="{LIME}"/>
    <path d="M1020,1451L1179,1438V1560L1089,1568Z" fill="url(#ruled)" opacity=".66"/>
    <path d="M0,1840L1179,1702V2556H0Z" fill="url(#lower)"/>
    <g clip-path="url(#lower-body)">
      <path d="M-70,1966L1209,1760V2010L-34,2348Z" fill="{PINK}"/>
      <path d="M-70,1992L1209,1779V1834L-34,2089Z" fill="{CORAL}"/>
      <path d="M-100,1768L1193,1515V2556H0Z" fill="url(#ink-screen)" opacity=".60"/>
      <path d="M-65,1790L1196,1578" fill="none" stroke="{PAPER}" stroke-width="6"/>
      <path d="M106,2590L804,1675" fill="none" stroke="{PAPER}" stroke-width="48" opacity=".66"/>
      <path d="M15,2480L709,1589" fill="none" stroke="{INK}" stroke-width="2"/>
      <path d="M32,2494L731,1597" fill="none" stroke="{INK}" stroke-width="2"/>
      {gear(222,2053,367,46,("#e75838",INK,PAPER,"#a64471","#fba274"),.10)}
      {gear(946,2078,465,57,("#6342be",INK,"#e9b3c6","#31226d","#9986df"),.23)}
      {arc(946,2078,424,149,226,ICE,13)}
      {arc(946,2078,407,227,291,CORAL,11)}
      {arc(946,2078,429,63,130,LIME,14)}
      {spring(946,2078,54,2.25,77,4.5,ICE,8,INK)}
      {gear(622,2362,306,40,(LIME,INK,PAPER,"#5d46a4","#ffda68"),.28)}
      {arc(622,2362,270,199,315,CORAL,12)}
      {arc(622,2362,266,39,157,INK,3)}
      {spring(622,2362,46,2.45,54,1.4,LIME,7,INK)}
    </g>
    <path d="M-15,2138L1179,2028V2351L0,2451Z" fill="{INK}"/>
    <path d="M-15,2138L1179,2028V2351L0,2451Z" fill="url(#separated-dots)" opacity=".18"/>
    <path d="M0,2140L1179,2032" stroke="#ad8bed" stroke-width="4"/>
    <path d="M0,2443L1179,2343" stroke="#FF8976" stroke-width="6"/>
    <path d="M-35,2219L237,2163L252,2202L-24,2264Z" fill="{ULTRA}"/>
    <path d="M-35,2219L237,2163L252,2202L-24,2264Z" fill="url(#ruled)" opacity=".48"/>
    <path d="M905,2193L1190,2130V2174L906,2230Z" fill="{CORAL}"/>
    <path d="M905,2193L1190,2130V2174L906,2230Z" fill="url(#ruled)" opacity=".55"/>
    <path d="M323,2150H445M471,2150H593M619,2150H779" fill="none" stroke="#7863b7" stroke-width="1.5"/>
    <path d="M323,2150h24" stroke="{LIME}" stroke-width="4"/>
    <path d="M471,2150h24" stroke="{ICE}" stroke-width="4"/>
    <path d="M619,2150h24" stroke="{CORAL}" stroke-width="4"/>
    <path d="M133,2242L229,2242M950,2195L1076,2195" stroke="{LIME}" stroke-width="3"/>
    {calibration_edge(132,2258,232,"#ac9be3")}
    {calibration_edge(942,2212,1077,"#ac9be3")}
    <path d="M0,2369L177,2397L0,2529Z" fill="{CORAL}"/>
    <path d="M1019,2400L1179,2334V2556H934Z" fill="{ULTRA}"/>
    <path d="M1019,2400L1179,2334V2556H934Z" fill="url(#separated-dots)" opacity=".6"/>
    <path d="M-42,2546L644,2463L716,2556H0Z" fill="{PAPER}"/>
    <path d="M-42,2546L644,2463L716,2556H0Z" fill="url(#ruled)" opacity=".36"/>
    </svg>'''


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(artwork(), encoding="utf-8", newline="\n")
