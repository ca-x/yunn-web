import type { APIRoute } from 'astro';
import { title, chapters, duration } from '../../tour.json';

export function getStaticPaths() {
  return ['zh', 'en', 'zh-chapters', 'en-chapters'].map(track => ({ params: { track } }));
}

const timestamp = (seconds: number) => new Date(seconds * 1000).toISOString().slice(11, 23);

export const GET: APIRoute = ({ params }) => {
  const lang = params.track!.startsWith('en') ? 'en' : 'zh';
  const cues = params.track!.endsWith('-chapters')
    ? chapters.map(({ start, name }) => ({ start, text: name[lang] }))
    : [
        { start: 0, text: title[lang] },
        ...chapters.flatMap(chapter => chapter.lines.map(line => ({ start: line.start, text: line[lang] }))),
      ];
  const lines = cues.map(({ start, text }, i) => {
    const end = cues[i + 1]?.start ?? duration;
    return `${timestamp(start)} --> ${timestamp(end)}\n${text}\n`;
  });
  return new Response(`WEBVTT\n\n${lines.join('\n')}`, { headers: { 'Content-Type': 'text/vtt' } });
};
