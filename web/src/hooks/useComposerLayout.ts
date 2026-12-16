/**
 * Раскладка и высота строки ввода ассистента.
 *
 * Отвечает ровно за два вопроса, которые больше никого в композере не касаются:
 *   1. помещается ли текст в одну строку рядом с кнопками (multiline);
 *   2. какой высоты должно быть поле под текущий текст.
 *
 * Решение о раскладке принимает СКРЫТОЕ ЗЕРКАЛО фиксированной «узкой» ширины —
 * той, что поле имеет в однострочном виде. Мерить высоту самого поля нельзя: в
 * многострочном виде оно шире, тот же текст снова влезает в строку, раскладка
 * сбрасывается, поле сужается — и так по кругу на каждую букву (поле дёргалось,
 * а текст мигал). Ширина решения обязана не зависеть от самого решения.
 */
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { LINE_HEIGHT_PX, singleLineFieldWidth } from '../lib/composerMetrics';

export interface ComposerLayout {
  /** Текст не помещается в строку: поле занимает всю ширину, кнопки — ниже. */
  multiline: boolean;
  /** Ряд целиком — по нему и по правой группе считается ширина поля. */
  rowRef: React.RefObject<HTMLDivElement>;
  /** Кнопка отправки. */
  tailRef: React.RefObject<HTMLDivElement>;
  /** Скрытое зеркало текста — его метрики обязаны совпадать с полем. */
  mirrorRef: React.RefObject<HTMLDivElement>;
  textareaRef: React.RefObject<HTMLTextAreaElement>;
}

export function useComposerLayout(draft: string): ComposerLayout {
  const rowRef = useRef<HTMLDivElement>(null);
  const tailRef = useRef<HTMLDivElement>(null);
  const mirrorRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const [multiline, setMultiline] = useState(false);

  // Текст читаем из ref, чтобы measure оставалась СТАБИЛЬНОЙ: иначе каждая
  // буква меняла бы её ссылку, а вместе с ней пересоздавался бы ResizeObserver
  // ниже (disconnect + new + observe на каждое нажатие клавиши).
  const draftRef = useRef(draft);

  const measure = useCallback(() => {
    const row = rowRef.current;
    const tail = tailRef.current;
    const mirror = mirrorRef.current;
    if (!row || !tail || !mirror) return;

    const narrow = singleLineFieldWidth(row.clientWidth, tail.offsetWidth);
    if (narrow === null) return;

    mirror.style.width = `${narrow}px`;
    // Пустая строка схлопнула бы зеркало в ноль — подставляем пробел, чтобы
    // мерить именно высоту одной строки.
    mirror.textContent = draftRef.current || ' ';
    setMultiline(mirror.offsetHeight > LINE_HEIGHT_PX);
  }, []);

  useLayoutEffect(() => {
    draftRef.current = draft;
    measure();
  }, [draft, measure]);

  useEffect(() => {
    const row = rowRef.current;
    const tail = tailRef.current;
    if (!row || !tail) return;
    const ro = new ResizeObserver(() => measure());
    ro.observe(row);
    ro.observe(tail);
    return () => ro.disconnect();
  }, [measure]);

  // Веб-шрифт догружается после первого рендера, и до этого момента зеркало
  // меряет ширину текста в запасном шрифте — раскладка могла залипнуть в
  // неверном состоянии до первого нажатия клавиши.
  useEffect(() => {
    let alive = true;
    document.fonts?.ready.then(() => {
      if (alive) measure();
    });
    return () => {
      alive = false;
    };
  }, [measure]);

  // Высота — уже по ФАКТИЧЕСКОЙ ширине текущей раскладки: 24px строка → до
  // 40vh, дальше внутренний скролл. Считаем от draft, а не от onInput: после
  // отправки поле чистится программно, и на onInput оно осталось бы растянутым
  // на высоту уже улетевшего сообщения.
  useLayoutEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = `${LINE_HEIGHT_PX}px`;
    const full = el.scrollHeight;
    // Потолок держит CSS (max-height: 40vh), а не арифметика по innerHeight:
    // во встроенном браузере innerHeight на монтировании бывает нулевым, и
    // поле схлопывалось бы в ноль. Скролл включаем, если высоту обрезало.
    el.style.height = `${full}px`;
    el.style.overflowY = el.clientHeight < full ? 'auto' : 'hidden';
  }, [draft, multiline]);

  return { multiline, rowRef, tailRef, mirrorRef, textareaRef };
}
