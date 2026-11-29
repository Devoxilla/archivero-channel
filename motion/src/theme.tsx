import React from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

export const YELLOW = '#FFD21F';
export const RED = '#E63228';
export const INK = '#111111';

// Brand fonts (brand/fonts, copied into the render's public folder by render.mjs)
let fontsLoaded: Promise<void> | null = null;
export const useFonts = () => {
  const [handle] = React.useState(() => delayRender('fonts'));
  React.useEffect(() => {
    if (!fontsLoaded) {
      const faces = [
        new FontFace('Anton', `url(${staticFile('fonts/Anton-Regular.ttf')})`),
        new FontFace('Montserrat', `url(${staticFile('fonts/Montserrat-ExtraBold.ttf')})`, {weight: '800'}),
      ];
      fontsLoaded = Promise.all(faces.map((f) => f.load().then((l) => (document as any).fonts.add(l)))).then(() => undefined);
    }
    fontsLoaded.then(() => continueRender(handle)).catch(() => continueRender(handle));
  }, [handle]);
};

// Yellow tag (same look as the edit's labels): Anton on yellow, black shadow
export const Tag: React.FC<{text: string; size?: number; style?: React.CSSProperties; color?: string; bg?: string}> = ({
  text, size = 46, style, color = INK, bg = YELLOW,
}) => (
  <div style={{display: 'inline-block', background: bg, color, fontFamily: 'Anton', fontSize: size, lineHeight: 1.1,
    padding: `${size * 0.12}px ${size * 0.32}px`, borderRadius: size * 0.16, boxShadow: `${size * 0.1}px ${size * 0.1}px 0 #000`,
    textTransform: 'uppercase', letterSpacing: 1, whiteSpace: 'nowrap', ...style}}>{text}</div>
);
