// What the animations of the site have in common: play, pause, and the moment that is shown.
import {useEffect, useRef, useState} from "react";

const still = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** length: the number of moments. seconds(at): how long this one stays. stage: the ref of the element that begins to play when it is seen. */
export default function usePlayer(length, seconds) {
  const [at, go] = useState(0);
  const [playing, play] = useState(false);
  const stage = useRef(null);
  const touched = useRef(false);  // the reader has used it: it does not begin by itself any more
  const ended = at === length - 1;

  useEffect(() => {  // it begins once, when the reader gets to it, and not for a reader who wants less motion
    if (still()) { return undefined; }
    const seen = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) { seen.disconnect(); if (!touched.current) { play(true); } } }, {threshold: .4});
    seen.observe(stage.current);
    return () => seen.disconnect();
  }, []);
  useEffect(() => {
    if (!playing) { return undefined; }
    const timer = setTimeout(() => (ended ? play(false) : go(at + 1)), seconds(at) * 1000);
    return () => clearTimeout(timer);
  });

  const jump = (to) => { touched.current = true; play(false); go(Math.max(0, Math.min(to, length - 1))); };
  const restart = () => { jump(0); play(!still()); };
  const toggle = () => { touched.current = true; if (ended && !playing) { go(0); } play(!playing); };
  return {stage, at, playing, ended, jump, toggle, restart};
}
