import { Body, Controller, Get, Param, Put, UseGuards } from '@nestjs/common';
import { ApiBearerAuth, ApiOperation, ApiTags } from '@nestjs/swagger';
import { ActiveCompany, ActiveUser } from 'src/common/decorators/active-company.decorator';
import { RequiresCompany } from 'src/common/decorators/requires-company.decorator';
import { RequiresCompanyGuard } from 'src/common/guards/requires-company.guard';
import { MeetingBoardService } from './meeting-board.service';
import { SaveMeetingBoardDto } from './dto/meeting-board.dto';

@ApiTags('office-meeting-board')
@ApiBearerAuth()
@UseGuards(RequiresCompanyGuard)
@RequiresCompany()
@Controller('office/meeting-board')
export class MeetingBoardController {
  constructor(private readonly boards: MeetingBoardService) {}

  @Get(':key')
  @ApiOperation({ summary: 'Isi papan ruang meeting (whiteboard | notes) office aktif' })
  get(@ActiveCompany() companyId: string, @Param('key') key: string) {
    return this.boards.get(companyId, key);
  }

  @Put(':key')
  @ApiOperation({ summary: 'Simpan papan ruang meeting (semua anggota office); disiarkan lewat SSE meeting-board.updated' })
  save(@ActiveCompany() companyId: string, @ActiveUser() user: { id?: string } | undefined, @Param('key') key: string, @Body() dto: SaveMeetingBoardDto) {
    return this.boards.save(companyId, user?.id, key, dto.data);
  }
}
