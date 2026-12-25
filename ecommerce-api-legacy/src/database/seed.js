const crypto = require('crypto');
const { ROLES, PAYMENT_STATUS } = require('../models/constants');

const UNKNOWN_PASSWORD_BYTES = 32;

async function seed({ config, authService, userModel, courseModel, enrollmentModel, paymentModel }) {
    // Sem a variável de ambiente a conta recebe uma senha aleatória que ninguém conhece.
    const seedHash = (password) => authService.hashPassword(
        password || crypto.randomBytes(UNKNOWN_PASSWORD_BYTES).toString('hex')
    );

    const cleanArchitecture = await courseModel.create({ title: 'Clean Architecture', price: 997.0, active: 1 });
    await courseModel.create({ title: 'Docker', price: 497.0, active: 1 });

    const student = await userModel.create({
        name: 'Leonan',
        email: 'leonan@fullcycle.com.br',
        passwordHash: seedHash(config.userSeedPassword),
        role: ROLES.USER,
    });
    await userModel.create({
        name: 'Admin',
        email: 'admin@fullcycle.com.br',
        passwordHash: seedHash(config.adminSeedPassword),
        role: ROLES.ADMIN,
    });

    const enrollment = await enrollmentModel.create(student.id, cleanArchitecture.id);
    await paymentModel.create(enrollment.id, cleanArchitecture.price, PAYMENT_STATUS.PAID);
}

module.exports = { seed };
