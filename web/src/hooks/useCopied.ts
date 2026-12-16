/**
 * Копирование текста с отметкой «скопировано» на пару секунд.
 *
 * Тот же десяток строк (writeText в try/catch + флаг + таймаут на сброс)
 * разъехался по кнопкам копирования, и вели они себя по-разному: где-то
 * галочка держалась полторы секунды, где-то две, где-то пустой буфер молча
 * ронял ошибку в консоль. Хук сводит их к одному поведению.
 *
 * Отличается от useCopyDeepLink: тот собирает диплинк и даёт тактильный отклик
 * миниаппа, здесь — произвольный текст и только визуальная отметка.
 */
import { useCallback, useEffect, useRef, useState } from 'react';

/** Сколько держится отметка «скопировано», мс. */
const COPIED_TIMEOUT_MS = 1500;

export function useCopied(timeoutMs: number = COPIED_TIMEOUT_MS) {
  const [copied, setCopied] = useState(false);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Размонтирование посреди отметки не должно дёргать setState у мёртвого
  // компонента — таймер снимаем вместе с ним.
  useEffect(
    () => () => {
      if (timerRef.current) clearTimeout(timerRef.current);
    },
    [],
  );

  const copy = useCallback(
    async (text: string) => {
      try {
        await navigator.clipboard.writeText(text);
      } catch {
        // Буфер недоступен (нет разрешения, небезопасный контекст) — молча:
        // рассказывать про это некому и нечего, действие просто не удалось.
        return;
      }
      setCopied(true);
      if (timerRef.current) clearTimeout(timerRef.current);
      timerRef.current = setTimeout(() => setCopied(false), timeoutMs);
    },
    [timeoutMs],
  );

  return { copied, copy };
}
