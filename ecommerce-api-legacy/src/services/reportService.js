const { PAYMENT_STATUS } = require('../models/constants');

module.exports = function createReportService({ reportModel }) {
    return {
        async getFinancialReport() {
            const rows = await reportModel.getCheckoutRows();
            const byCourse = new Map();

            for (const row of rows) {
                if (!byCourse.has(row.course_id)) {
                    byCourse.set(row.course_id, { course: row.course_title, revenue: 0, students: [] });
                }

                const courseData = byCourse.get(row.course_id);
                if (row.student_name) {
                    courseData.students.push({ student: row.student_name, paid: row.amount || 0 });
                    if (row.status === PAYMENT_STATUS.PAID) courseData.revenue += row.amount;
                }
            }

            return Array.from(byCourse.values());
        },
    };
};
