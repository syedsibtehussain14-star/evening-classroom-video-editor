import React from 'react';
import { Composition } from 'remotion';
import { KineticTitle, KineticTitleProps } from './KineticTitle';
import {
  DiagonalWipe,
  EndCard,
  OverlayCard,
  OverlayCardProps,
} from './CulturesOverlays';
import {
  CornerBadgeProps,
  CornerVectorBadge,
  EveningClassroomIntro,
  KineticWordPopup,
  KineticWordPopupProps,
  VectorCultureAB,
  VectorDiffusionFlow,
  VectorEveningOutro,
  VectorHighVsLowCulture,
  VectorKineticQuote,
  VectorSocietyGrid,
  VectorSubcultureIcons,
} from './EveningClassroomVectors';
import { EveningClassroomCulturalIntro } from './EveningClassroomCulturalIntro';
import {
  KineticDefinitionProps,
  KineticDefinitionSlide,
  LectureOverviewOpener,
  LectureOverviewOpenerProps,
  LectureRecapSidebar,
  LectureRecapSidebarProps,
} from './EveningClassroomV3Slides';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition<KineticTitleProps>
        id="KineticTitle"
        component={KineticTitle}
        durationInFrames={60}
        fps={30}
        width={1280}
        height={720}
        defaultProps={{
          title: 'AUTONOMOUS AI VIDEO EDITOR',
          subtitle: 'Remotion Kinetic Motion Engine Ready',
          accentColor: '#38bdf8',
        }}
      />
      <Composition<OverlayCardProps>
        id="OverlayCard"
        component={OverlayCard}
        durationInFrames={120}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          variant: 'concept',
          tag: 'SOCIOLOGY',
          title: 'CULTURE',
          subtitle: 'Norms · Symbols · Languages',
          accentColor: '#38BDF8',
          position: 'bottom-left',
        }}
      />
      <Composition
        id="DiagonalWipe"
        component={DiagonalWipe}
        durationInFrames={14}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="EndCard"
        component={EndCard}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
      />

      {/* Evening Classroom v2 Vector Animations */}
      <Composition
        id="EveningClassroomIntro"
        component={EveningClassroomIntro}
        durationInFrames={135}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="VectorCultureAB"
        component={VectorCultureAB}
        durationInFrames={135}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="VectorHighVsLowCulture"
        component={VectorHighVsLowCulture}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="VectorSubcultureIcons"
        component={VectorSubcultureIcons}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="VectorSocietyGrid"
        component={VectorSocietyGrid}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="VectorKineticQuote"
        component={VectorKineticQuote}
        durationInFrames={135}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="VectorDiffusionFlow"
        component={VectorDiffusionFlow}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="VectorEveningOutro"
        component={VectorEveningOutro}
        durationInFrames={165}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="EveningClassroomCulturalIntro"
        component={EveningClassroomCulturalIntro}
        durationInFrames={255}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition<KineticWordPopupProps>
        id="KineticWordPopup"
        component={KineticWordPopup}
        durationInFrames={90}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          text: 'WORLD OF CULTURES',
          color: '#A3E635',
        }}
      />
      <Composition<CornerBadgeProps>
        id="CornerVectorBadge"
        component={CornerVectorBadge}
        durationInFrames={105}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          emoji: '🏛️',
          label: 'SOCIAL CLASS',
          accentColor: '#FF6B00',
        }}
      />
      <Composition<KineticDefinitionProps>
        id="KineticDefinitionSlide"
        component={KineticDefinitionSlide}
        durationInFrames={120}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          eyebrow: 'KEY DEFINITION',
          lines: [
            [{ text: 'CULTURE IS THE ' }, { text: 'FABRIC', accent: true }, { text: ' THAT' }],
            [{ text: 'BINDS SOCIETY', accent: true }, { text: ' TOGETHER.' }],
          ],
          theme: 'crimson',
          subnote: '',
        }}
      />
      <Composition<LectureOverviewOpenerProps>
        id="LectureOverviewOpener"
        component={LectureOverviewOpener}
        durationInFrames={135}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          title: 'CULTURES & SUBCULTURES',
          subtitle: 'LECTURE OUTLINE',
          items: [
            { num: '01', label: 'High vs. Popular Culture & Class' },
            { num: '02', label: 'Mainstream, Subcultures & Power' },
            { num: '03', label: 'Ethnocentrism vs. Multiculturalism' },
            { num: '04', label: 'Functionalism, Conflict & Change' },
          ],
        }}
      />
      <Composition<LectureRecapSidebarProps>
        id="LectureRecapSidebar"
        component={LectureRecapSidebar}
        durationInFrames={825}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          bullets: [
            { text: 'HIGH VS POPULAR CULTURE & SOCIAL CLASS', startSec: 0, endSec: 5.7 },
            { text: 'MAINSTREAM, SUBCULTURES & POWER', startSec: 5.7, endSec: 9.5 },
            { text: 'ETHNOCENTRISM VS MULTICULTURALISM', startSec: 9.5, endSec: 14.8 },
            { text: 'COUNTERCULTURES & CULTURAL CHANGE', startSec: 14.8, endSec: 20.0 },
            { text: 'FUNCTIONALISM & CONFLICT THEORY', startSec: 20.0, endSec: 26.0 },
          ],
        }}
      />
    </>
  );
};
