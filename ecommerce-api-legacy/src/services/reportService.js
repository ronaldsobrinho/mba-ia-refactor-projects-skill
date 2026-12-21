const { PAYMENT_STATUS } = require('../utils/constants');

function createReportService({ reportModel }) {
    return {
        async buildFinancialReport() {
            const rows = await reportModel.findCourseSalesRows();
            const reportByCourseId = new Map();

            for (const row of rows) {
                if (!reportByCourseId.has(row.course_id)) {
                    reportByCourseId.set(row.course_id, { course: row.course_title, revenue: 0, students: [] });
                }

                if (row.enrollment_id === null) continue;

                const courseData = reportByCourseId.get(row.course_id);
                if (row.payment_status === PAYMENT_STATUS.PAID) {
                    courseData.revenue += row.payment_amount;
                }
                courseData.students.push({
                    student: row.student_name ?? 'Unknown',
                    paid: row.payment_amount ?? 0,
                });
            }

            return Array.from(reportByCourseId.values());
        },
    };
}

module.exports = { createReportService };
