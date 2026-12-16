export const CONTROL_SIZE_PX = 39;
export const LINE_HEIGHT_PX = 24;
const ROW_GAP_PX = 4; // gap-x-1

export function singleLineFieldWidth(rowWidth: number, tailWidth: number): number | null {
  const width = rowWidth - tailWidth - ROW_GAP_PX;
  return width > 0 ? width : null;
}
