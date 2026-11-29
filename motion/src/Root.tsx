import React from 'react';
import {Composition} from 'remotion';
import {MapScene} from './MapScene';
import {ChapterCard} from './ChapterCard';
import {EndScreen} from './EndScreen';

// Every composition is 1920x1080 at 25 fps (the edit's frame rate). Duration comes from the job (props.seconds).
const FPS = 25;
const dur = ({props}: {props: any}) => ({durationInFrames: Math.max(1, Math.round((props.seconds || 2) * FPS))});

export const Root: React.FC = () => (
  <>
    <Composition id="MapScene" component={MapScene as any} width={1920} height={1080} fps={FPS}
      durationInFrames={250} defaultProps={{seconds: 10, map: 'kashmir', beats: []}} calculateMetadata={dur} />
    <Composition id="ChapterCard" component={ChapterCard as any} width={1920} height={1080} fps={FPS}
      durationInFrames={45} defaultProps={{seconds: 1.8, num: 1, title: 'A Line on a Map', bg: ''}} calculateMetadata={dur} />
    <Composition id="EndScreen" component={EndScreen as any} width={1920} height={1080} fps={FPS}
      durationInFrames={375} defaultProps={{seconds: 15, bgs: [], line: 'Every war starts at the brink.'}} calculateMetadata={dur} />
  </>
);
