from datetime import date, datetime

from app.core.exceptions import (
    BodyCompositionNotFoundException,
    BodyMeasurementsNotFoundException,
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.entities.body_composition import BodyComposition
from app.entities.body_measurements import BodyMeasurements
from app.entities.user import Gender, User
from app.repositories.body_composition_repository import (
    BodyCompositionRepository,
)
from app.repositories.body_measurements_repository import (
    BodyMeasurementsRepository,
)
from app.repositories.user_repository import UserRepository
from app.services.log import LOG


class BodyCompositionServices:
    def __init__(
        self,
        body_composition_repository: BodyCompositionRepository,
        user_repository: UserRepository,
        body_measurements_repository: BodyMeasurementsRepository,
    ):
        LOG.info("__init__")
        LOG.debug(
            "body_composition_repository: %s", body_composition_repository
        )
        LOG.debug("user_repository: %s", user_repository)
        LOG.debug(
            "body_measurements_repository: %s", body_measurements_repository
        )
        self.repository = body_composition_repository
        self.user_repository = user_repository
        self.bm_repository = body_measurements_repository

    async def create_body_composition(
        self, body_composition: BodyComposition
    ) -> BodyComposition:
        LOG.info("create_body_composition")
        LOG.debug("body_composition: %s", body_composition)
        if body_composition.id:
            LOG.error("Attempt to set ID for a new body composition")
            raise CannotSetIdException(
                "Cannot set ID for a new body composition"
            )

        if not body_composition.id_user:
            LOG.error("User ID must be provided")
            raise ValueError("User ID must be provided")

        user = await self.user_repository.get_user_by_id(
            body_composition.id_user
        )
        if not user or user.id is None:
            LOG.error("User with ID %s not found", body_composition.id_user)
            raise UserNotFoundException(
                f"User with ID {body_composition.id_user} not found"
            )

        if body_composition.weight is None:
            LOG.warning("Weight not provided")
            return await self.repository.create_body_composition(
                body_composition
            )

        if body_composition.id_measurements is None:
            LOG.warning("Body measurements ID not provided")
            return await self.repository.create_body_composition(
                body_composition
            )

        estimation = await self.estimate_body_composition_given_user(
            body_composition
        )

        if (
            body_composition.fat_percentage is None
            and body_composition.fat_kg is None
        ):
            LOG.info("Estimating body composition for missing fat values")
            body_composition.fat_percentage = estimation.fat_percentage
            body_composition.fat_kg = estimation.fat_kg
        elif (
            body_composition.fat_percentage is None
            and body_composition.fat_kg is not None
        ):
            LOG.info("Estimating body composition for missing fat percentage")
            body_composition.fat_percentage = (
                body_composition.fat_kg / body_composition.weight * 100
            )
        elif (
            body_composition.fat_kg is None
            and body_composition.fat_percentage is not None
        ):
            LOG.info("Estimating body composition for missing fat mass")
            body_composition.fat_kg = (
                body_composition.fat_percentage / 100 * body_composition.weight
            )

        if (
            body_composition.muscle_percentage is None
            and body_composition.muscle_kg is None
        ):
            LOG.info("Estimating body composition for missing muscle values")
            body_composition.muscle_percentage = estimation.muscle_percentage
            body_composition.muscle_kg = estimation.muscle_kg
        elif (
            body_composition.muscle_percentage is None
            and body_composition.muscle_kg is not None
        ):
            LOG.info(
                "Estimating body composition for missing muscle percentage"
            )
            body_composition.muscle_percentage = (
                body_composition.muscle_kg / body_composition.weight * 100
            )
        elif (
            body_composition.muscle_kg is None
            and body_composition.muscle_percentage is not None
        ):
            LOG.info("Estimating body composition for missing muscle mass")
            body_composition.muscle_kg = (
                body_composition.muscle_percentage
                / 100
                * body_composition.weight
            )

        if (
            body_composition.water_percentage is None
            and body_composition.water_kg is None
        ):
            LOG.info("Estimating body composition for missing water values")
            body_composition.water_percentage = estimation.water_percentage
            body_composition.water_kg = estimation.water_kg
        elif (
            body_composition.water_percentage is None
            and body_composition.water_kg is not None
        ):
            LOG.info("Estimating body composition for missing water percentage")
            body_composition.water_percentage = (
                body_composition.water_kg / body_composition.weight * 100
            )
        elif (
            body_composition.water_kg is None
            and body_composition.water_percentage is not None
        ):
            LOG.info("Estimating body composition for missing water mass")
            body_composition.water_kg = (
                body_composition.water_percentage
                / 100
                * body_composition.weight
            )

        if (
            body_composition.bone_percentage is None
            and body_composition.bone_kg is None
        ):
            LOG.info("Estimating body composition for missing bone values")
            body_composition.bone_percentage = estimation.bone_percentage
            body_composition.bone_kg = estimation.bone_kg
        elif (
            body_composition.bone_percentage is None
            and body_composition.bone_kg is not None
        ):
            LOG.info("Estimating body composition for missing bone percentage")
            body_composition.bone_percentage = (
                body_composition.bone_kg / body_composition.weight * 100
            )
        elif (
            body_composition.bone_kg is None
            and body_composition.bone_percentage is not None
        ):
            LOG.info("Estimating body composition for missing bone mass")
            body_composition.bone_kg = (
                body_composition.bone_percentage / 100 * body_composition.weight
            )

        return await self.repository.create_body_composition(body_composition)

    async def delete_body_composition(self, body_composition_id: int) -> None:
        LOG.info("delete_body_composition")
        LOG.debug("body_composition_id: %s", body_composition_id)
        body_composition_db = await self.repository.get_body_composition_by_id(
            body_composition_id
        )
        if not body_composition_db:
            LOG.error(
                "Body composition with ID %s not found", body_composition_id
            )
            raise BodyCompositionNotFoundException(
                f"Body composition with ID {body_composition_id} not found"
            )
        await self.repository.delete_body_composition(body_composition_id)

    async def estimate_body_composition_given_user(
        self, body_composition: BodyComposition
    ) -> BodyComposition:
        LOG.info("estimate_body_composition_given_user")
        LOG.debug("body_composition: %s", body_composition)
        if not body_composition.id_user:
            LOG.error("User ID is not provided in body composition")
            raise ValueError("User ID must be provided")
        bms_db = await self.bm_repository.get_body_measurement_by_user_id(
            body_composition.id_user
        )
        if len(bms_db) == 0:
            LOG.error(
                "No body measurements found for user with ID %s",
                body_composition.id_user,
            )
            raise BodyMeasurementsNotFoundException(
                f"No body measurements found for user with ID {body_composition.id_user}"
            )
        bm_db = bms_db[-1]
        if bm_db.id is None:
            LOG.error("Body measurements with ID %s not found", bm_db.id)
            raise BodyMeasurementsNotFoundException(
                f"Body measurements with ID {bm_db.id} not found"
            )
        body_composition.id_measurements = bm_db.id
        return await self.estimate_body_composition_given_measurements(
            body_composition
        )

    async def estimate_body_composition_given_measurements(
        self, body_composition: BodyComposition
    ) -> BodyComposition:
        LOG.info("estimate_body_composition_given_measurements")
        LOG.debug("body_composition: %s", body_composition)

        if not body_composition.id_measurements:
            LOG.error(
                "Body measurements ID is not provided in body composition"
            )
            raise ValueError("Body measurements ID must be provided")

        body_measurements = await self.bm_repository.get_body_measurement_by_id(
            body_composition.id_measurements
        )

        if not body_measurements or body_measurements.id is None:
            LOG.error(
                "Body measurements with ID %s not found",
                body_composition.id_measurements,
            )
            raise BodyMeasurementsNotFoundException(
                f"Body measurements with ID {body_composition.id_measurements} not found"
            )

        if body_measurements.id_user is None:
            LOG.error("User ID in body measurements must be provided")
            raise UserNotFoundException(
                "User ID in body measurements must be provided"
            )

        user_db = await self.user_repository.get_user_by_id(
            body_measurements.id_user
        )

        if not user_db or user_db.id is None:
            LOG.error("User with ID %s not found", body_measurements.id_user)
            raise UserNotFoundException(
                f"User with ID {body_measurements.id_user} not found"
            )

        if user_db.date_of_birth is None:
            LOG.info("User date of birth is not provided")
            return body_composition

        if body_measurements.measure_date is None:
            LOG.info("Body measurements date is not provided")
            return body_composition

        if body_composition.weight is None:
            LOG.info("Body composition weight is not provided")
            return body_composition

        age = await calculate_age(
            user_db.date_of_birth, body_measurements.measure_date
        )

        visceral_fat = None
        try:
            visceral_fat = await visceral_fat_formula(
                user_db, body_measurements, age
            )
        except ValueError as err:
            LOG.error("Error calculating visceral fat: %s", err)

        fat_percentage = None
        fat_kg = None
        try:
            fat_percentage = await fat_percentage_formula(
                user_db, body_measurements
            )
            fat_kg = body_composition.weight * fat_percentage / 100
        except ValueError as err:
            LOG.error("Error calculating fat percentage: %s", err)

        water_percentage = None
        water_kg = None
        try:
            water_percentage = await water_percentage_formula(
                user_db, body_measurements, age, body_composition.weight
            )
            water_kg = body_composition.weight * water_percentage / 100
        except ValueError as err:
            LOG.error("Error calculating water percentage: %s", err)

        bone_percentage = None
        bone_kg = None
        try:
            bone_percentage = await bone_percentage_formula(
                user_db, body_measurements, age, body_composition.weight
            )
            bone_kg = body_composition.weight * bone_percentage / 100
        except ValueError as err:
            LOG.error("Error calculating bone percentage: %s", err)

        muscle_percentage = None
        muscle_kg = None
        try:
            muscle_percentage = await muscle_percentage_formula(
                user_db, body_measurements, age, body_composition.weight
            )
            muscle_kg = body_composition.weight * muscle_percentage / 100
        except ValueError as err:
            LOG.error("Error calculating muscle percentage: %s", err)

        body_composition = BodyComposition(
            id_user=body_measurements.id_user,
            id_measurements=body_measurements.id,
            is_bone_estimated=True,
            is_fat_estimated=True,
            is_muscle_estimated=True,
            is_visceral_fat_estimated=True,
            is_water_estimated=True,
            visceral_fat=visceral_fat,
            fat_percentage=fat_percentage,
            water_percentage=water_percentage,
            bone_percentage=bone_percentage,
            muscle_percentage=muscle_percentage,
            fat_kg=fat_kg,
            water_kg=water_kg,
            bone_kg=bone_kg,
            muscle_kg=muscle_kg,
        )

        return body_composition

    async def get_body_composition_by_id(
        self, id: int
    ) -> BodyComposition | None:
        LOG.info("getting_body_composition_by_id")
        LOG.debug("id: %s", id)
        bc_db = await self.repository.get_body_composition_by_id(id)
        return bc_db

    async def get_body_compositions_by_user_id(
        self, user_id: int
    ) -> list[BodyComposition]:
        LOG.info("getting_body_compositions_by_user_id")
        LOG.debug("user_id: %s", user_id)
        user_db = await self.user_repository.get_user_by_id(user_id)
        if not user_db:
            raise UserNotFoundException(f"User with ID {user_id} not found")
        return await self.repository.get_body_composition_by_user_id(user_id)

    async def get_body_compositions(self) -> list[BodyComposition]:
        LOG.info("getting_body_compositions")
        bcs_db = await self.repository.get_body_compositions()
        return bcs_db

    async def update_body_composition(
        self, id: int, body_composition: BodyComposition
    ) -> BodyComposition:
        LOG.info("updating_body_composition")
        LOG.debug("id: %s", id)
        LOG.debug("body_composition: %s", body_composition)
        if body_composition.id and body_composition.id != id:
            LOG.error("Cannot change ID of the body composition")
            raise CannotChangeIdException(
                "Cannot change ID of the body composition"
            )
        body_composition_db = await self.repository.get_body_composition_by_id(
            id
        )
        if not body_composition_db:
            LOG.error("Body composition with ID %s not found", id)
            raise BodyCompositionNotFoundException(
                f"Body composition with ID {id} not found"
            )
        if (
            body_composition.id_user
            and body_composition.id_user != body_composition_db.id_user
        ):
            LOG.error("Cannot change user ID of the body composition")
            raise CannotChangeIdException(
                "Cannot change user ID of the body composition"
            )
        return await self.repository.update_body_composition(
            id, body_composition
        )


async def calculate_age(date_of_birth: date, measure_date: datetime) -> int:
    """
    Calculate age based on date of birth and measurement date.

    Args:
        date_of_birth: The user's date of birth
        measure_date: The date when the measurements were taken
    Returns:
        The calculated age in years
    """
    LOG.info("calculating_age")
    LOG.debug("date_of_birth: %s", date_of_birth)
    LOG.debug("measure_date: %s", measure_date)
    age = measure_date.year - date_of_birth.year

    if (measure_date.month, measure_date.day) < (
        date_of_birth.month,
        date_of_birth.day,
    ):
        age -= 1

    return age


async def visceral_fat_formula(
    user: User, msmnt: BodyMeasurements, age: int
) -> float:
    """
    Calculate visceral fat area (VFA).

    This implementation mocks the necessary user and measurement data for the
    calculation. In a real implementation, data would be retrieved from the
    database.

    [1](https://doi.org/10.3389/fendo.2022.916124)
    > Liu H, Yang D, Li S, Xiao Y, Tu Y, Peng D, Bao Y, Han J and Yu H
    > A Reliable Estimate of Visceral Fat Area From Simple Anthropometric
    > Measurements in Chinese Overweight and Obese Individuals.
    >
    > Front.
    > Endocrinol.
    > 13:916124.
    > 2022

    Args:
        user: The user object containing necessary information for the calculation
        msmnt: The body measurements object containing necessary measurements
        age: The age of the user at the time of measurement
    Returns:
        The calculated visceral fat area (VFA) in cm²
    """
    LOG.info("calculating_visceral_fat")
    LOG.debug("user: %s", user)
    LOG.debug("msmnt: %s", msmnt)
    LOG.debug("age: %s", age)
    if msmnt.waist is None:
        LOG.error("Waist must be provided for estimation.")
        raise ValueError("Waist must be provided for estimation.")
    if msmnt.neck is None:
        LOG.error("Neck must be provided for estimation.")
        raise ValueError("Neck must be provided for estimation.")

    if user.gender not in [Gender.MALE, Gender.FEMALE]:
        LOG.error("Gender must be 'MALE' or 'FEMALE' for estimation.")
        raise ValueError("Gender must be 'MALE' or 'FEMALE' for estimation.")

    if user.gender == Gender.MALE:
        vfa_liu = 3.7 * age + 2.4 * msmnt.waist + 5.5 * msmnt.neck - 443.6
    else:
        vfa_liu = 2.8 * age + 1.7 * msmnt.waist + 6.5 * msmnt.neck - 367.3

    return max(vfa_liu, 0)


async def fat_percentage_formula(user: User, msmnt: BodyMeasurements) -> float:
    """
    Calculate fat percentage based on weight and other measurements.

    This implementation mocks the necessary user and measurement data for the
    calculation. In a real implementation, data would be retrieved from the
    database.

    [1](https://doi.org/10.1038/s41598-018-29362-1)
    > Woolcott, Orison O. and Bergman, Richard N.
    >
    > Relative fat mass (RFM) as a new estimator of whole-body fat percentage ─
    > A cross-sectional study in American adult individuals
    >
    > Scientific Reports
    > 2018

    Args:
        user: The user object containing necessary information for the calculation
        msmnt: The body measurements object containing necessary measurements (height and waist must be provided)
    Returns:
        The calculated fat percentage as a decimal (e.g., 0.15 for 15%)
    """
    LOG.info("calculating_fat_percentage")
    LOG.debug("user: %s", user)
    LOG.debug("msmnt: %s", msmnt)
    if msmnt.height is None:
        LOG.error("Height must be provided for estimation.")
        raise ValueError("Height must be provided for estimation.")
    if msmnt.waist is None:
        LOG.error("Waist must be provided for estimation.")
        raise ValueError("Waist must be provided for estimation.")
    if user.gender not in [Gender.MALE, Gender.FEMALE]:
        LOG.error("Gender must be 'MALE' or 'FEMALE' for estimation.")
        raise ValueError("Gender must be 'MALE' or 'FEMALE' for estimation.")

    if user.gender == Gender.MALE:
        bf_woolcott = 76 - 20 * (msmnt.height / msmnt.waist)
    else:
        bf_woolcott = 64 - 20 * (msmnt.height / msmnt.waist)

    bf_woolcott_perc = bf_woolcott / 100

    return max(min(bf_woolcott_perc, 1.0), 0.0)


async def water_percentage_formula(
    user: User, msmnt: BodyMeasurements, age: int, weight: float
) -> float:
    """
    Calculate water percentage based on Watson formula.

    This implementation mocks the necessary user and measurement data for the
    calculation. In a real implementation, data would be retrieved from the
    database.

    > [1](https://doi.org/10.1093/ajcn/33.1.27)
    > Watson PE, Watson ID, Batt RD
    >
    > Total body water volumes for adult males and females estimated from simple anthropometric measurements.
    >
    > Am J Clin Nutrition
    > 1980

    Args:
        user: The user object containing necessary information for the calculation
        msmnt: The body measurements object containing necessary measurements
        age: The age of the user at the time of measurement
        weight: The weight of the user to calculate water percentage for
    Returns:
        The calculated water percentage as a decimal (e.g., 0.60 for 60%)
    """
    LOG.info("calculating_water_percentage")
    LOG.debug("user: %s", user)
    LOG.debug("msmnt: %s", msmnt)
    LOG.debug("age: %s", age)
    LOG.debug("weight: %s", weight)
    if msmnt.height is None:
        LOG.error("Height must be provided for estimation.")
        raise ValueError("Height must be provided for estimation.")
    if msmnt.waist is None:
        LOG.error("Waist must be provided for estimation.")
        raise ValueError("Waist must be provided for estimation.")

    if user.gender not in [Gender.MALE, Gender.FEMALE]:
        LOG.error("Gender must be 'MALE' or 'FEMALE' for estimation.")
        raise ValueError("Gender must be 'MALE' or 'FEMALE' for estimation.")

    if user.gender == Gender.MALE:
        water_watson = (
            2.447 - 0.09156 * age + 0.1074 * msmnt.height + 0.3362 * weight
        )
    else:
        water_watson = -2.097 + 0.1069 * msmnt.height + 0.2466 * weight

    water_perc = water_watson / weight

    return max(min(water_perc, 1.0), 0.0)


async def bone_percentage_formula(
    user: User,
    msmnt: BodyMeasurements,
    age: int,
    weight: float,
    body_fat_percentage: float = 0.15,
) -> float:
    """
    Calculate[1] bone mineral compositon percentage.

    This implementation mocks the necessary user and measurement data for the
    calculation. In a real implementation, data would be retrieved from the
    database.

    [1] (https://doi.org/10.1016/j.smhs.2023.09.003)
    > Justin Aflatooni, Steven Martin, Adib Edilbi, Pranav Gadangi,
    > William Singer, Robert Loving, Shreya Domakonda, Nandini Solanki, Patrick
    > C. McCulloch, Bradley Lambert
    >
    > A novel non-invasive method for predicting bone mineral density and
    > fracture risk using demographic and anthropometric measures,
    >
    > Sports Medicine and Health Science,
    > Volume 5, Issue 4,
    > 2023,
    > Pages 308-313,
    > ISSN 2666-3376,

    Args:
        user: The user object containing necessary information for the calculation
        msmnt: The body measurements object containing necessary measurements
        age: The age of the user at the time of measurement
        weight: The weight of the user to calculate bone percentage for
        body_fat_percentage: The body fat percentage of the user
    Returns:
        The calculated bone mass percentage as a decimal (e.g., 0.05 for 5%)
    """
    LOG.info("calculating_bone_percentage")
    LOG.debug("user: %s", user)
    LOG.debug("msmnt: %s", msmnt)
    LOG.debug("age: %s", age)
    LOG.debug("weight: %s", weight)
    LOG.debug("body_fat_percentage: %s", body_fat_percentage)
    if msmnt.height is None:
        LOG.error("Height must be provided for estimation.")
        raise ValueError("Height must be provided for estimation.")

    if msmnt.shoulders is None:
        LOG.error("Shoulders measurement must be provided for estimation.")
        raise ValueError(
            "Shoulders measurement must be provided for estimation."
        )

    if msmnt.trunk is None:
        LOG.error("Trunk measurement must be provided for estimation.")
        raise ValueError("Trunk measurement must be provided for estimation.")

    if msmnt.pelvis is None:
        LOG.error("Pelvis measurement must be provided for estimation.")
        raise ValueError("Pelvis measurement must be provided for estimation.")

    if user.gender not in [Gender.MALE, Gender.FEMALE]:
        LOG.error("Gender must be 'MALE' or 'FEMALE' for estimation.")
        raise ValueError("Gender must be 'MALE' or 'FEMALE' for estimation.")

    bmc_kg_aflatooni = (
        0.0158 * msmnt.height
        - 0.0024 * age
        + 0.1712 * (user.gender == Gender.MALE)
        + 0.0314 * weight * (1 - body_fat_percentage)
        + 0.001 * weight * body_fat_percentage
        + 0.0089 * msmnt.shoulders
        - 0.0145 * msmnt.trunk
        - 0.0278 * msmnt.pelvis
        - 0.507
    )

    bone_perc = bmc_kg_aflatooni / weight

    return max(min(bone_perc, 1.0), 0.0)


async def muscle_percentage_formula(
    user: User, msmnt: BodyMeasurements, age: int, weight: float
) -> float:
    """
    Calculate appendicular skeletal muscle mass percentage.

    This implementation mocks the necessary user and measurement data for the
    calculation. In a real implementation, data would be retrieved from the
    database.

    [1] (https://doi.org/10.1249/01.mss.0000152804.93039.ce)
    > POORTMANS, JACQUES R.1; BOISSEAU, NATHALIE4; MORAINE, JEAN-JACQUES2;
    >   MORENO-REYES, RODRIGO3; GOLDMAN, SERGE3.
    >
    > Estimation of Total-Body Skeletal Muscle Mass in Children and Adolescents.
    >
    > Medicine & Science in Sports & Exercise 37(2):p 316-322, February 2005.

    Args:
        user: The user object containing necessary information for the calculation
        msmnt: The body measurements object containing necessary measurements
        age: The age of the user at the time of measurement
        weight: The weight of the user to calculate muscle percentage for
    Returns:
        The calculated muscle mass percentage as a decimal (e.g., 0.40 for 40%)
    """
    LOG.info("calculating_muscle_percentage")
    LOG.debug("user: %s", user)
    LOG.debug("msmnt: %s", msmnt)
    LOG.debug("age: %s", age)
    LOG.debug("weight: %s", weight)

    if msmnt.height is None:
        LOG.error("Height must be provided for estimation.")
        raise ValueError("Height must be provided for estimation.")

    if msmnt.left_arm is None or msmnt.right_arm is None:
        LOG.error(
            "Both left and right arm measurements must be provided for estimation."
        )
        raise ValueError(
            "Both left and right arm measurements must be provided for estimation."
        )

    if msmnt.left_leg is None or msmnt.right_leg is None:
        LOG.error(
            "Both left and right leg measurements must be provided for estimation."
        )
        raise ValueError(
            "Both left and right leg measurements must be provided for estimation."
        )

    if msmnt.left_calf is None or msmnt.right_calf is None:
        LOG.error(
            "Both left and right calf measurements must be provided for estimation."
        )
        raise ValueError(
            "Both left and right calf measurements must be provided for estimation."
        )

    if user.gender not in [Gender.MALE, Gender.FEMALE]:
        LOG.error("Gender must be 'MALE' or 'FEMALE' for estimation.")
        raise ValueError("Gender must be 'MALE' or 'FEMALE' for estimation.")

    poortmans_asm_kg = (
        msmnt.height
        / 100
        * (
            0.0064 * msmnt.left_arm * msmnt.right_arm
            + 0.0032 * msmnt.left_leg * msmnt.right_leg
            + 0.0015 * msmnt.left_calf * msmnt.right_calf
        )
        + 2.56 * (user.gender == Gender.MALE)
        + 0.136 * age
    )

    poortmans_asm_perc = poortmans_asm_kg / weight

    return max(min(poortmans_asm_perc, 1.0), 0.0)
