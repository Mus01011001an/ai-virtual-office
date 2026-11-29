-- Additive only: tabel baru papan ruang meeting (whiteboard Excalidraw + catatan TV) per office.
CREATE TABLE IF NOT EXISTS "meeting_board" (
    "id" TEXT NOT NULL,
    "companyId" TEXT NOT NULL,
    "key" TEXT NOT NULL,
    "data" JSONB NOT NULL DEFAULT '{}',
    "updatedById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    CONSTRAINT "meeting_board_pkey" PRIMARY KEY ("id")
);
CREATE UNIQUE INDEX IF NOT EXISTS "meeting_board_companyId_key_key" ON "meeting_board"("companyId", "key");
CREATE INDEX IF NOT EXISTS "meeting_board_companyId_idx" ON "meeting_board"("companyId");
