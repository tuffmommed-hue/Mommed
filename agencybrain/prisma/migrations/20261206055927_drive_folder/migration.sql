-- AlterTable
ALTER TABLE "Client" ADD COLUMN     "driveError" TEXT,
ADD COLUMN     "driveFolderId" TEXT,
ADD COLUMN     "driveFolderName" TEXT,
ADD COLUMN     "driveSyncedAt" TIMESTAMP(3);
