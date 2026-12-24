import React from 'react';
import {Composition} from 'remotion';
import {FunFact, FunFactProps} from './FunFact';
import {Horror} from './Horror';
import {Film} from './Film';
import {Panjang} from './Panjang';
import {Dokumenter} from './Dokumenter';

export const FPS = 30;

export const Root: React.FC = () => (
  <>
  <Composition
    id="FunFact"
    component={FunFact as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={300}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.ceil(((props as unknown as FunFactProps).duration || 10) * FPS),
    })}
  />
  <Composition
    id="FaktaSeram"
    component={Horror as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={300}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.ceil(((props as unknown as FunFactProps).duration || 10) * FPS),
    })}
  />
  <Composition
    id="Film"
    component={Film as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={300}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.ceil(((props as unknown as FunFactProps).duration || 10) * FPS),
    })}
  />
  <Composition
    id="Panjang"
    component={Panjang as unknown as React.FC<Record<string, unknown>>}
    width={1920}
    height={1080}
    fps={FPS}
    durationInFrames={300}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.ceil(((props as unknown as FunFactProps).duration || 10) * FPS),
    })}
  />
  <Composition
    id="Dokumenter"
    component={Dokumenter as unknown as React.FC<Record<string, unknown>>}
    width={1920}
    height={1080}
    fps={FPS}
    durationInFrames={300}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.ceil(((props as unknown as FunFactProps).duration || 10) * FPS),
    })}
  />
  </>
);
