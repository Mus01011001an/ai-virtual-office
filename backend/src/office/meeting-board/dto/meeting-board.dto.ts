import { IsObject } from 'class-validator';

export const MEETING_BOARD_KEYS = ['whiteboard', 'notes'] as const;
export type MeetingBoardKey = (typeof MEETING_BOARD_KEYS)[number];

export class SaveMeetingBoardDto {
  /** whiteboard: { elements, appState?, preview? (data URL) } · notes: { text } */
  @IsObject()
  data!: Record<string, unknown>;
}
