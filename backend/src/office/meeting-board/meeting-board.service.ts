import { BadRequestException, Injectable } from '@nestjs/common';
import { Prisma } from '@prisma/client';
import { DatabaseService } from 'src/database/database.service';
import { OfficeEventsService } from '../realtime/office-events.service';
import { MEETING_BOARD_KEYS, type MeetingBoardKey } from './dto/meeting-board.dto';

/** Batas ukuran isi papan (elemen + pratinjau) agar satu baris tidak membengkak. */
const MAX_BYTES = 1_500_000;

@Injectable()
export class MeetingBoardService {
  constructor(
    private readonly prisma: DatabaseService,
    private readonly events: OfficeEventsService,
  ) {}

  private assertKey(key: string): asserts key is MeetingBoardKey {
    if (!(MEETING_BOARD_KEYS as readonly string[]).includes(key)) throw new BadRequestException('Papan tidak dikenal');
  }

  async get(companyId: string, key: string) {
    this.assertKey(key);
    const row = await this.prisma.meetingBoard.findUnique({ where: { companyId_key: { companyId, key } } });
    return { key, data: (row?.data as Record<string, unknown>) ?? {}, updatedAt: row?.updatedAt ?? null, updatedById: row?.updatedById ?? null };
  }

  async save(companyId: string, userId: string | undefined, key: string, data: Record<string, unknown>) {
    this.assertKey(key);
    if (Buffer.byteLength(JSON.stringify(data)) > MAX_BYTES) throw new BadRequestException('Isi papan terlalu besar');
    const json = data as Prisma.InputJsonValue;
    const row = await this.prisma.meetingBoard.upsert({
      where: { companyId_key: { companyId, key } },
      create: { companyId, key, data: json, updatedById: userId ?? null },
      update: { data: json, updatedById: userId ?? null },
    });
    const out = { key, data: row.data as Record<string, unknown>, updatedAt: row.updatedAt, updatedById: row.updatedById };
    this.events.emit(companyId, 'meeting-board.updated', out);
    return out;
  }
}
